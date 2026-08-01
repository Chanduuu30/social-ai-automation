"""
Scheduler Database Repository Layer.
"""

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.scheduler import JobExecutionLog, ScheduledJob
from backend.src.repositories.base import BaseRepository


class ScheduledJobRepository(BaseRepository[ScheduledJob]):
    """Repository managing ScheduledJob entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(ScheduledJob, session)

    async def get_active_jobs() -> list[ScheduledJob]:
        """Retrieves all active scheduled jobs."""
        stmt = select(ScheduledJob).where(
            ScheduledJob.is_deleted == False,  # noqa: E712
            ScheduledJob.status == "ACTIVE",
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())


class JobExecutionLogRepository(BaseRepository[JobExecutionLog]):
    """Repository managing JobExecutionLog audit entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(JobExecutionLog, session)
