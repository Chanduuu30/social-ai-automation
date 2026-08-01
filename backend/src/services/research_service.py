"""
Research Engine Business Logic Service Layer.
"""

from typing import Sequence
import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.research import ResearchSource, ResearchTopic
from backend.src.repositories.research import ResearchSourceRepository, ResearchTopicRepository
from backend.src.research.collector import ResearchCollector
from backend.src.schemas.research import ResearchRequest, ResearchResultResponse, SourceItemResponse


class ResearchService:
    """Service orchestrating multi-source research queries, collection, and persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.topic_repo = ResearchTopicRepository(session)
        self.source_repo = ResearchSourceRepository(session)
        self.collector = ResearchCollector()

    async def execute_research(self, req: ResearchRequest) -> ResearchResultResponse:
        """Triggers multi-source information collection, deduplication, and trust scoring."""
        # 1. Create Topic DB Record
        topic = ResearchTopic(
            query=req.query,
            description=req.description,
            target_languages=req.target_languages,
        )
        topic = await self.topic_repo.create(topic)

        # 2. Collect raw multi-source items
        raw_items = await self.collector.collect_all(req.query, req.rss_urls)

        # 3. Save sources in database
        sources: list[ResearchSource] = []
        for raw in raw_items:
            source = ResearchSource(
                topic_id=topic.id,
                url=raw.url,
                title=raw.title,
                summary=raw.summary,
                source_type=raw.source_type,
                trust_score=raw.trust_score,
                is_verified=raw.trust_score >= 0.85,
                raw_content=raw.raw_content,
                metadata_json=raw.metadata,
            )
            created_source = await self.source_repo.create(source)
            sources.append(created_source)

        avg_trust = (
            sum(s.trust_score for s in sources) / len(sources) if sources else 0.0
        )

        return ResearchResultResponse(
            id=topic.id,
            query=topic.query,
            description=topic.description,
            target_languages=topic.target_languages,
            total_sources_found=len(sources),
            average_trust_score=round(avg_trust, 2),
            sources=[SourceItemResponse.model_validate(s) for s in sources],
            created_at=topic.created_at,
        )

    async def list_topics(self, skip: int = 0, limit: int = 100) -> Sequence[ResearchTopic]:
        """Lists active research topics."""
        return await self.topic_repo.get_multi(skip=skip, limit=limit)

    async def get_topic_result(self, topic_id: uuid.UUID) -> ResearchResultResponse:
        """Retrieves single research topic result and associated sources."""
        topic = await self.topic_repo.get_with_sources(topic_id)
        if not topic:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Research topic '{topic_id}' not found.",
            )

        sources = topic.sources
        avg_trust = (
            sum(s.trust_score for s in sources) / len(sources) if sources else 0.0
        )

        return ResearchResultResponse(
            id=topic.id,
            query=topic.query,
            description=topic.description,
            target_languages=topic.target_languages,
            total_sources_found=len(sources),
            average_trust_score=round(avg_trust, 2),
            sources=[SourceItemResponse.model_validate(s) for s in sources],
            created_at=topic.created_at,
        )
