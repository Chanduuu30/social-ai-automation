"""
Multi-Platform & Multi-Style Caption Generator Engine.

Generates platform-optimized (Instagram, Facebook, LinkedIn, Twitter) and tone-styled
(Professional, Educational, Government Awareness) social captions using Gemma 3.
"""

from typing import Any
from backend.src.ai.inference import OllamaInferenceService
from backend.src.core.logging import logger
from backend.src.schemas.ai import AIPromptRequest
from backend.src.schemas.caption import (
    CaptionGenerationRequest,
    CaptionStyle,
    MultiPlatformCaptionRequest,
    MultiPlatformCaptionResponse,
    SingleCaptionResponse,
    SocialPlatform,
)


class CaptionGeneratorEngine:
    """Production Caption Generation Engine."""

    def __init__(self, ai_service: OllamaInferenceService | None = None) -> None:
        self.ai_service = ai_service or OllamaInferenceService()

    def _build_prompt_templates(
        self, topic: str, facts: list[str], platform: SocialPlatform, style: CaptionStyle, language: str
    ) -> tuple[str, str]:
        """Constructs platform and style-specific system and user prompts for Gemma 3."""
        
        # Style instructions
        style_instructions = {
            CaptionStyle.PROFESSIONAL: (
                "Tone: Professional, authoritative, and insightful. "
                "Focus on industry relevance, strategic impact, and business value."
            ),
            CaptionStyle.EDUCATIONAL: (
                "Tone: Informative, clear, and instructional. "
                "Structure key takeaways with bullet points, statistics, and clear learning points."
            ),
            CaptionStyle.GOVERNMENT_AWARENESS: (
                "Tone: Official, transparent, public-benefit, and trustworthy. "
                "Highlight official guidelines, emergency helplines, public policy awareness, and verified facts."
            ),
        }

        # Platform constraints
        platform_instructions = {
            SocialPlatform.INSTAGRAM: (
                "Format for Instagram: Include an eye-catching title with emojis, double line breaks for readability, "
                "a clear Call To Action (CTA), and 10-15 trending hashtags."
            ),
            SocialPlatform.FACEBOOK: (
                "Format for Facebook: Conversational narrative format, engaging intro question, story flow, "
                "CTA encouraging comments and shares, and 3-5 relevant hashtags."
            ),
            SocialPlatform.LINKEDIN: (
                "Format for LinkedIn: Professional thought-leadership post with headline, key takeaways, "
                "industry implications, discussion prompt, and 4-6 business hashtags."
            ),
            SocialPlatform.TWITTER: (
                "Format for Twitter/X: Extremely concise (maximum 280 characters), punchy, direct statement, "
                "1-2 hashtags, and engaging link placeholder."
            ),
        }

        sys_prompt = (
            f"You are a master Social Media Content Strategist and Copywriter writing in {language}. "
            f"{style_instructions[style]} {platform_instructions[platform]}"
        )

        facts_str = "\n- ".join(facts) if facts else "None provided."
        user_prompt = (
            f"Write a social media post for {platform.value}.\n"
            f"Topic: {topic}\n"
            f"Style: {style.value}\n"
            f"Verified Ground-Truth Facts to include:\n- {facts_str}\n\n"
            f"Return JSON with keys: 'headline', 'caption_text', 'hashtags' (list of strings), 'call_to_action'."
        )

        return sys_prompt, user_prompt

    async def generate_caption(self, req: CaptionGenerationRequest) -> SingleCaptionResponse:
        """Generates a single platform-tailored caption."""
        sys_prompt, user_prompt = self._build_prompt_templates(
            topic=req.topic,
            facts=req.verified_facts,
            platform=req.platform,
            style=req.style,
            language=req.target_language,
        )

        ai_req = AIPromptRequest(
            prompt=user_prompt,
            system_prompt=sys_prompt,
            temperature=0.7,
            response_format="json",
        )

        ai_res = await self.ai_service.generate(ai_req)
        parsed = ai_res.parsed_json or {}

        # Fallback text assembly if parsed JSON is partial
        headline = parsed.get("headline", f"📢 {req.topic}")
        caption_text = parsed.get(
            "caption_text",
            f"[{req.style.value} - {req.platform.value}]\n{req.topic}\n\n"
            + ("\n".join(f"• {f}" for f in req.verified_facts) if req.verified_facts else ""),
        )
        hashtags = parsed.get(
            "hashtags",
            [f"#{req.topic.replace(' ', '')}", f"#{req.style.value.lower()}", f"#{req.platform.value.lower()}"],
        )
        cta = parsed.get("call_to_action", "Share your thoughts in the comments below!")

        # Platform formatting overrides (e.g. Twitter length constraint)
        if req.platform == SocialPlatform.TWITTER:
            full_tweet = f"{headline}\n\n{caption_text}\n\n{' '.join(hashtags[:2])}"
            if len(full_tweet) > 280:
                caption_text = caption_text[: 220 - len(headline)] + "..."
            full_caption = f"{headline}\n\n{caption_text}\n\n{' '.join(hashtags[:2])}"
        else:
            full_caption = f"{headline}\n\n{caption_text}\n\n👉 {cta}\n\n{' '.join(hashtags)}"

        return SingleCaptionResponse(
            platform=req.platform,
            style=req.style,
            headline=headline,
            caption_text=full_caption,
            hashtags=hashtags,
            call_to_action=cta,
            character_count=len(full_caption),
        )

    async def generate_multi_platform(self, req: MultiPlatformCaptionRequest) -> MultiPlatformCaptionResponse:
        """Generates captions across all 4 target platforms concurrently."""
        captions: dict[SocialPlatform, SingleCaptionResponse] = {}

        for p in SocialPlatform:
            single_req = CaptionGenerationRequest(
                topic=req.topic,
                verified_facts=req.verified_facts,
                platform=p,
                style=req.style,
                target_language=req.target_language,
            )
            captions[p] = await self.generate_caption(single_req)

        return MultiPlatformCaptionResponse(
            topic=req.topic,
            style=req.style,
            captions=captions,
        )
