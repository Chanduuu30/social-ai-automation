"""
Built-in Node Implementations and Factory Registry for Workflow Engine.
"""

from typing import Any, Type
import uuid
from backend.src.workflow.node_base import BaseNode
from backend.src.core.logging import logger


class PassthroughNode(BaseNode):
    """Simple node that passes input context directly through."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        output_key = self.parameters.get("output_key", f"{self.node_id}_output")
        return {output_key: "passthrough_success"}


class ActionNode(BaseNode):
    """Generic action node applying key transformations or parameter updates."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        output_key = self.parameters.get("output_key", "result")
        value = self.parameters.get("value", True)
        
        # Support simple template parameter substitution from context
        if isinstance(value, str) and value.startswith("$context."):
            ctx_path = value.replace("$context.", "")
            value = context.get(ctx_path, None)

        return {output_key: value}


class ConditionalNode(BaseNode):
    """Conditional evaluation node evaluating boolean expressions on context keys."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        field = self.parameters.get("field")
        operator = self.parameters.get("operator", "==")
        expected_value = self.parameters.get("value")

        actual_value = context.get(field) if field else None
        
        condition_result = False
        if operator == "==":
            condition_result = actual_value == expected_value
        elif operator == "!=":
            condition_result = actual_value != expected_value
        elif operator == ">":
            condition_result = (actual_value or 0) > expected_value
        elif operator == "<":
            condition_result = (actual_value or 0) < expected_value
        elif operator == "is_not_none":
            condition_result = actual_value is not None
        elif operator == "is_true":
            condition_result = bool(actual_value)

        logger.info(f"ConditionalNode [{self.node_id}] evaluated '{field} {operator} {expected_value}' -> {condition_result}")
        return {"_branch_condition": condition_result, f"{self.node_id}_result": condition_result}


class ParallelBranchNode(BaseNode):
    """Parallel branch coordination node."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        return {f"{self.node_id}_status": "parallel_branch_initialized"}


class ResearchNode(BaseNode):
    """Workflow node triggering multi-source research queries."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.research.collector import ResearchCollector

        query = self.parameters.get("query", context.get("query", "Latest AI Developments"))
        rss_urls = self.parameters.get("rss_urls", context.get("rss_urls", []))

        collector = ResearchCollector()
        sources = await collector.collect_all(query=query, rss_urls=rss_urls)

        formatted_sources = [
            {
                "url": s.url,
                "title": s.title,
                "summary": s.summary,
                "source_type": s.source_type.value,
                "trust_score": s.trust_score,
            }
            for s in sources
        ]

        return {
            "research_query": query,
            "research_sources": formatted_sources,
            "top_source": formatted_sources[0] if formatted_sources else None,
        }


class SearchNode(BaseNode):
    """Workflow node executing DuckDuckGo search queries."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.search.duckduckgo import DuckDuckGoSearchClient
        from backend.src.schemas.search import SearchRequest

        query = self.parameters.get("query", context.get("query", "AI Technology"))
        page = self.parameters.get("page", 1)
        page_size = self.parameters.get("page_size", 10)

        client = DuckDuckGoSearchClient()
        response = await client.search(
            SearchRequest(query=query, page=page, page_size=page_size)
        )

        return {
            "search_query": query,
            "search_results": [r.model_dump() for r in response.results],
            "total_results": response.total_results,
            "has_next_page": response.has_next_page,
        }


class ScraperNode(BaseNode):
    """Workflow node executing HTML, RSS, or PDF content extraction."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.scraper.engine import ScraperEngine
        from backend.src.schemas.scraper import ScrapeRequest

        url = self.parameters.get("url", context.get("url"))
        if not url:
            raise ValueError(f"ScraperNode [{self.node_id}] requires 'url' parameter.")

        is_dynamic = self.parameters.get("is_dynamic", False)
        engine = ScraperEngine()
        scraped_data = await engine.scrape(
            ScrapeRequest(url=url, is_dynamic=is_dynamic)
        )

        return {
            "scraped_url": url,
            "scraped_title": scraped_data["title"],
            "scraped_author": scraped_data["author"],
            "scraped_published_date": scraped_data["published_date"],
            "scraped_content": scraped_data["content"],
            "scraped_language": scraped_data["language"],
            "scraped_images": scraped_data["images"],
        }


class CleanerNode(BaseNode):
    """Workflow node sanitizing and cleaning raw text or HTML content."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.utils.cleaner import ContentCleanerEngine
        from backend.src.schemas.cleaner import CleanContentRequest

        raw_content = self.parameters.get(
            "raw_content", context.get("scraped_content", context.get("raw_content", ""))
        )
        if not raw_content:
            return {"cleaned_text": "", "cleaned_word_count": 0}

        cleaner = ContentCleanerEngine()
        res = cleaner.clean(CleanContentRequest(raw_content=raw_content))

        return {
            "cleaned_text": res.clean_text,
            "cleaned_word_count": res.word_count,
            "original_character_count": res.original_character_count,
            "cleaned_character_count": res.cleaned_character_count,
        }


class KnowledgeNode(BaseNode):
    """Workflow node merging multiple articles into structured facts, stats, tips, and helplines."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.knowledge.extractor import KnowledgeExtractorEngine
        from backend.src.schemas.knowledge import ArticleInput

        topic_query = self.parameters.get("topic_query", context.get("topic_query", "Extracted Knowledge"))
        articles_data = self.parameters.get("articles", context.get("articles", []))

        if not articles_data and context.get("scraped_content"):
            articles_data = [
                {
                    "url": context.get("scraped_url", "https://example.com"),
                    "title": context.get("scraped_title", "Source Article"),
                    "content": context.get("scraped_content"),
                    "trust_score": 0.8,
                }
            ]

        articles = [ArticleInput(**art) for art in articles_data]
        extractor = KnowledgeExtractorEngine()
        knowledge_dict = extractor.extract_knowledge(topic_query, articles)

        return {
            "knowledge_base": knowledge_dict,
            "extracted_facts_count": len(knowledge_dict["facts"]),
            "extracted_stats_count": len(knowledge_dict["statistics"]),
            "extracted_tips_count": len(knowledge_dict["tips"]),
            "extracted_gov_guidelines_count": len(knowledge_dict["gov_guidelines"]),
            "extracted_helplines_count": len(knowledge_dict["helplines"]),
        }


class FactVerificationNode(BaseNode):
    """Workflow node verifying candidate facts and rejecting low-confidence unsupported items."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.fact_verification.verifier import FactVerificationEngine
        from backend.src.schemas.knowledge import ArticleInput

        statements = self.parameters.get("statements", [])
        if not statements and context.get("knowledge_base"):
            kb_facts = context["knowledge_base"].get("facts", [])
            statements = [f["statement"] for f in kb_facts if isinstance(f, dict)]

        articles_data = self.parameters.get("reference_articles", context.get("articles", []))
        if not articles_data and context.get("scraped_content"):
            articles_data = [
                {
                    "url": context.get("scraped_url", "https://example.com"),
                    "title": context.get("scraped_title", "Reference"),
                    "content": context.get("scraped_content"),
                    "trust_score": 0.85,
                }
            ]

        articles = [ArticleInput(**art) for art in articles_data]
        verifier = FactVerificationEngine()
        batch_res = verifier.verify_batch(statements, articles)

        return {
            "verified_facts": [f.model_dump() for f in batch_res.verified_facts],
            "rejected_facts": [f.model_dump() for f in batch_res.rejected_facts],
            "verified_count": batch_res.total_verified,
            "rejected_count": batch_res.total_rejected,
        }


class LLMInferenceNode(BaseNode):
    """Workflow node executing Gemma 3 model inference via Ollama."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.ai.inference import OllamaInferenceService
        from backend.src.schemas.ai import AIPromptRequest

        template = self.parameters.get("prompt_template_name", "custom")
        prompt = self.parameters.get("prompt", context.get("prompt", "Summarize research."))
        response_format = self.parameters.get("response_format", "text")
        
        # Merge node parameters and context for template variables
        params = {**context, **self.parameters.get("parameters", {})}

        service = OllamaInferenceService()
        res = await service.generate(
            AIPromptRequest(
                prompt_template_name=template,
                prompt=prompt,
                parameters=params,
                response_format=response_format,
            )
        )

        return {
            "ai_completion_text": res.completion_text,
            "ai_parsed_json": res.parsed_json,
            "ai_latency_ms": res.latency_ms,
            "ai_model": res.model,
        }


class CaptionNode(BaseNode):
    """Workflow node generating multi-platform and multi-style social media captions."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.caption.generator import CaptionGeneratorEngine
        from backend.src.schemas.caption import (
            CaptionGenerationRequest,
            CaptionStyle,
            MultiPlatformCaptionRequest,
            SocialPlatform,
        )

        topic = self.parameters.get("topic", context.get("topic_query", context.get("research_query", "AI Innovations")))
        facts = self.parameters.get("verified_facts", [])
        if not facts and context.get("verified_facts"):
            facts = [f["statement"] for f in context["verified_facts"] if isinstance(f, dict)]

        style_str = self.parameters.get("style", "PROFESSIONAL")
        style = CaptionStyle(style_str)

        engine = CaptionGeneratorEngine()

        if self.parameters.get("multi_platform", True):
            multi_res = await engine.generate_multi_platform(
                MultiPlatformCaptionRequest(topic=topic, verified_facts=facts, style=style)
            )
            formatted_captions = {
                k.value: v.model_dump() for k, v in multi_res.captions.items()
            }
            return {
                "topic": topic,
                "captions": formatted_captions,
            }
        else:
            platform_str = self.parameters.get("platform", "INSTAGRAM")
            single_res = await engine.generate_caption(
                CaptionGenerationRequest(
                    topic=topic,
                    verified_facts=facts,
                    platform=SocialPlatform(platform_str),
                    style=style,
                )
            )
            return {
                "caption": single_res.model_dump(),
            }


class TranslationNode(BaseNode):
    """Workflow node translating English social content into Telugu while preserving formatting & hashtags."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.schemas.translation import TranslationRequest
        from backend.src.translation.engine import TranslationEngine

        text = self.parameters.get("text", context.get("cleaned_text", context.get("scraped_content", "")))
        if not text and context.get("caption"):
            text = context["caption"].get("caption_text", "")

        target_lang = self.parameters.get("target_language", "Telugu")
        engine = TranslationEngine()

        res = await engine.translate(
            TranslationRequest(
                text=text,
                source_language="English",
                target_language=target_lang,
                preserve_hashtags=self.parameters.get("preserve_hashtags", True),
                preserve_formatting=self.parameters.get("preserve_formatting", True),
            )
        )

        return {
            "translated_text": res.translated_text,
            "target_language": res.target_language,
            "hashtags_preserved": res.hashtags_preserved,
            "translation_latency_ms": res.latency_ms,
        }


class ImagePromptNode(BaseNode):
    """Workflow node generating AI image prompts for Posters, Carousels, Instagram, Facebook, and Awareness Campaigns."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.image_prompt.generator import ImagePromptGeneratorEngine
        from backend.src.schemas.image_prompt import (
            CarouselPromptRequest,
            ImageFormat,
            ImagePromptRequest,
            ImageStyle,
        )

        topic = self.parameters.get("topic", context.get("topic_query", context.get("research_query", "AI Image Visual")))
        fmt_str = self.parameters.get("format", "INSTAGRAM")
        style_str = self.parameters.get("style", "DIGITAL_ART_3D")

        engine = ImagePromptGeneratorEngine()

        if fmt_str == "CAROUSEL":
            slide_count = self.parameters.get("slide_count", 4)
            carousel_res = await engine.generate_carousel_prompts(
                CarouselPromptRequest(topic=topic, slide_count=slide_count, style=ImageStyle(style_str))
            )
            return {
                "carousel_image_prompts": [s.model_dump() for s in carousel_res.slides],
                "total_slides": carousel_res.total_slides,
            }
        else:
            single_res = await engine.generate_prompt(
                ImagePromptRequest(
                    topic=topic,
                    format=ImageFormat(fmt_str),
                    style=ImageStyle(style_str),
                    color_palette=self.parameters.get("color_palette", []),
                )
            )
            return {
                "image_prompt": single_res.model_dump(),
            }


class PublishingNode(BaseNode):
    """Workflow node triggering content publishing or queueing for social channels."""

    async def process(self, context: dict[str, Any]) -> dict[str, Any]:
        from backend.src.publishing.registry import PublisherRegistry
        from backend.src.schemas.publishing import PublishingItemPayload

        platform = self.parameters.get("platform", "INSTAGRAM")
        topic = self.parameters.get("topic", context.get("topic_query", "Social Update"))
        caption_text = self.parameters.get("caption_text", context.get("translated_text", ""))

        payload = PublishingItemPayload(
            post_id=uuid.uuid4(),
            platform=platform,
            topic=topic,
            caption_text=caption_text,
        )

        publisher = PublisherRegistry.get_publisher(platform)
        res = await publisher.publish(payload)

        return {
            "publishing_status": "SUCCESS" if res.success else "FAILED",
            "external_post_id": res.external_post_id,
            "publishing_platform": platform,
        }


class NodeFactory:
    """Factory Pattern Registry for instantiating Workflow Nodes by type string."""

    _registry: dict[str, Type[BaseNode]] = {
        "passthrough": PassthroughNode,
        "action": ActionNode,
        "condition": ConditionalNode,
        "parallel": ParallelBranchNode,
        "research": ResearchNode,
        "search": SearchNode,
        "scraper": ScraperNode,
        "cleaner": CleanerNode,
        "knowledge": KnowledgeNode,
        "fact_verification": FactVerificationNode,
        "ai_inference": LLMInferenceNode,
        "caption": CaptionNode,
        "translation": TranslationNode,
        "image_prompt": ImagePromptNode,
        "publishing": PublishingNode,
    }

    @classmethod
    def register_node(cls, type_name: str, node_cls: Type[BaseNode]) -> None:
        """Registers a custom node class dynamically."""
        cls._registry[type_name] = node_cls
        logger.info(f"Registered workflow node type: '{type_name}' -> {node_cls.__name__}")

    @classmethod
    def create_node(
        cls,
        type_name: str,
        node_id: str,
        name: str,
        parameters: dict[str, Any] | None = None,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ) -> BaseNode:
        """Instantiates a registered BaseNode instance."""
        node_cls = cls._registry.get(type_name)
        if not node_cls:
            raise ValueError(f"Unknown node type '{type_name}'. Registered types: {list(cls._registry.keys())}")
        return node_cls(
            node_id=node_id,
            name=name,
            parameters=parameters,
            max_retries=max_retries,
            retry_delay=retry_delay,
        )
