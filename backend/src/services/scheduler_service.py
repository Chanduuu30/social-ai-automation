"""
Scheduler Business Logic Service Layer.
"""

from typing import Sequence
import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.scheduler import JobStatus, ScheduledJob
from backend.src.repositories.scheduler import ScheduledJobRepository
from backend.src.schemas.scheduler import ScheduledJobCreate
from backend.src.scheduler.engine import SchedulerEngine
from backend.src.services.workflow_service import WorkflowService


class SchedulerService:
    """Service managing scheduled jobs lifecycle and engine registration."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.job_repo = ScheduledJobRepository(session)
        self.engine = SchedulerEngine.get_instance()

    async def create_job(self, job_in: ScheduledJobCreate) -> ScheduledJob:
        """Creates a new scheduled job and registers it with APScheduler."""
        # Ensure target workflow definition exists
        wf_service = WorkflowService(self.session)
        await wf_service.get_definition(job_in.workflow_id)

        job = ScheduledJob(
            name=job_in.name,
            workflow_id=job_in.workflow_id,
            schedule_type=job_in.schedule_type,
            hour=job_in.hour,
            minute=job_in.minute,
            day_of_week=job_in.day_of_week,
            day_of_month=job_in.day_of_month,
            cron_expression=job_in.cron_expression,
            max_retries=job_in.max_retries,
            payload_context=job_in.payload_context,
            status=JobStatus.ACTIVE,
        )
        created_job = await self.job_repo.create(job)
        self.engine.register_job(created_job)
        return created_job

    async def list_jobs(self, skip: int = 0, limit: int = 100) -> Sequence[ScheduledJob]:
        """Lists registered scheduled jobs."""
        return await self.job_repo.get_multi(skip=skip, limit=limit)

    async def get_job(self, job_id: uuid.UUID) -> ScheduledJob:
        """Retrieves a single scheduled job by ID."""
        job = await self.job_repo.get_by_id(job_id)
        if not job:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Scheduled job '{job_id}' not found.",
            )
        return job

    async def pause_job(self, job_id: uuid.UUID) -> ScheduledJob:
        """Pauses an active scheduled job."""
        job = await self.get_job(job_id)
        job.status = JobStatus.PAUSED
        updated_job = await self.job_repo.update(job)
        self.engine.pause_job(job_id)
        return updated_job

    async def resume_job(self, job_id: uuid.UUID) -> ScheduledJob:
        """Resumes a paused scheduled job."""
        job = await self.get_job(job_id)
        job.status = JobStatus.ACTIVE
        updated_job = await self.job_repo.update(job)
        self.engine.register_job(updated_job)
        return updated_job

    async def run_job_now(self, job_id: uuid.UUID) -> None:
        """Manually triggers an immediate execution run of a scheduled job."""
        job = await self.get_job(job_id)
        await self.engine.execute_job_now(job.id)

    async def delete_job(self, job_id: uuid.UUID) -> bool:
        """Deletes a scheduled job and removes it from APScheduler."""
        await self.get_job(job_id)
        self.engine.remove_job(job_id)
        return await self.job_repo.delete(job_id)
