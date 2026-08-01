"""
Scheduler Engine REST API Controllers.
"""

from typing import Sequence
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.models.scheduler import ScheduledJob
from backend.src.schemas.scheduler import ScheduledJobCreate, ScheduledJobResponse
from backend.src.services.scheduler_service import SchedulerService

router = APIRouter(prefix="/scheduler", tags=["Scheduler Engine"])


@router.post(
    "/jobs",
    response_model=ScheduledJobResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new scheduled workflow job",
)
async def create_scheduled_job(
    job_in: ScheduledJobCreate,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> ScheduledJob:
    """Creates a new recurring scheduled job (Daily, Weekly, Monthly, Cron, Manual)."""
    service = SchedulerService(session)
    return await service.create_job(job_in)


@router.get(
    "/jobs",
    response_model=list[ScheduledJobResponse],
    summary="List all scheduled jobs",
)
async def list_scheduled_jobs(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[ScheduledJob]:
    """Lists registered scheduled jobs."""
    service = SchedulerService(session)
    return await service.list_jobs(skip=skip, limit=limit)


@router.post(
    "/jobs/{job_id}/run",
    status_code=status.HTTP_200_OK,
    summary="Trigger immediate manual run of scheduled job",
)
async def trigger_manual_run(
    job_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Manually triggers background execution run for a job."""
    service = SchedulerService(session)
    await service.run_job_now(job_id)
    return {"message": f"Triggered manual run for scheduled job '{job_id}'."}


@router.post(
    "/jobs/{job_id}/pause",
    response_model=ScheduledJobResponse,
    summary="Pause active scheduled job",
)
async def pause_job(
    job_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> ScheduledJob:
    """Pauses recurring schedule for a job."""
    service = SchedulerService(session)
    return await service.pause_job(job_id)


@router.post(
    "/jobs/{job_id}/resume",
    response_model=ScheduledJobResponse,
    summary="Resume paused scheduled job",
)
async def resume_job(
    job_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> ScheduledJob:
    """Resumes recurring schedule for a paused job."""
    service = SchedulerService(session)
    return await service.resume_job(job_id)


@router.delete(
    "/jobs/{job_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete scheduled job",
)
async def delete_job(
    job_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> None:
    """Deletes a scheduled job definition."""
    service = SchedulerService(session)
    await service.delete_job(job_id)
