"""
Dashboard Database Repository Layer.
"""

import uuid
from typing import Sequence
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.dashboard import PostApprovalStatus, PostItem, SystemLog, SystemSetting
from backend.src.repositories.base import BaseRepository


class PostItemRepository(BaseRepository[PostItem]):
    """Repository managing PostItem entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(PostItem, session)

    async def get_by_status(self, status: PostApprovalStatus, skip: int = 0, limit: int = 100) -> Sequence[PostItem]:
        stmt = select(PostItem).where(PostItem.status == status).offset(skip).limit(limit)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def count_by_status(self, status: PostApprovalStatus) -> int:
        stmt = select(func.count(PostItem.id)).where(PostItem.status == status)
        res = await self.session.execute(stmt)
        return res.scalar_one() or 0


class SystemLogRepository(BaseRepository[SystemLog]):
    """Repository managing SystemLog entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(SystemLog, session)


class SystemSettingRepository(BaseRepository[SystemSetting]):
    """Repository managing SystemSetting entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(SystemSetting, session)

    async def get_by_key(self, key: str) -> SystemSetting | None:
        stmt = select(SystemSetting).where(SystemSetting.key == key)
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()
