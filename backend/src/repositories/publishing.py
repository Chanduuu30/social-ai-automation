"""
Publishing Log Database Repository Layer.
"""

import uuid
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.publishing import PublishingLog, PublishingStatus
from backend.src.repositories.base import BaseRepository


class PublishingLogRepository(BaseRepository[PublishingLog]):
    """Repository managing PublishingLog entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(PublishingLog, session)

    async def get_by_status(
        self, status: PublishingStatus, skip: int = 0, limit: int = 100
    ) -> Sequence[PublishingLog]:
        stmt = select(PublishingLog).where(PublishingLog.status == status).offset(skip).limit(limit)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def get_history_by_post(self, post_id: uuid.UUID) -> Sequence[PublishingLog]:
        stmt = select(PublishingLog).where(PublishingLog.post_id == post_id)
        res = await self.session.execute(stmt)
        return res.scalars().all()
