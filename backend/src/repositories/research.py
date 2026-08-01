"""
Research Database Repository Layer.
"""

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.research import ResearchSource, ResearchTopic
from backend.src.repositories.base import BaseRepository


class ResearchTopicRepository(BaseRepository[ResearchTopic]):
    """Repository managing ResearchTopic entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(ResearchTopic, session)

    async def get_with_sources(self, topic_id: uuid.UUID) -> ResearchTopic | None:
        """Retrieves research topic with attached research sources."""
        stmt = select(ResearchTopic).where(ResearchTopic.id == topic_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


class ResearchSourceRepository(BaseRepository[ResearchSource]):
    """Repository managing ResearchSource entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(ResearchSource, session)
