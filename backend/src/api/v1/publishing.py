"""
Publishing Engine REST API Controllers.
"""

from typing import Sequence
import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.publishing import PublishingLog, PublishingStatus
from backend.src.models.user import User
from backend.src.publishing.pipeline import PublishingPipelineService
from backend.src.schemas.publishing import PublishingLogResponse

router = APIRouter(prefix="/publishing", tags=["Publishing Engine"])


@router.post(
    "/publish/{post_id}",
    response_model=PublishingLogResponse,
    status_code=status.HTTP_200_OK,
    summary="Publish an approved post item to the target social media platform",
)
async def publish_approved_post(
    post_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> PublishingLog:
    """Prepares approved content and dispatches it through the platform publisher provider."""
    service = PublishingPipelineService(session)
    return await service.publish_post(post_id)


@router.post(
    "/retry/{log_id}",
    response_model=PublishingLogResponse,
    status_code=status.HTTP_200_OK,
    summary="Retry a failed publishing log execution",
)
async def retry_failed_publishing_log(
    log_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> PublishingLog:
    """Retries publishing for a failed execution log with attempt tracking."""
    service = PublishingPipelineService(session)
    return await service.retry_failed_publish(log_id)


@router.get(
    "/history",
    response_model=list[PublishingLogResponse],
    summary="List social media publishing history logs",
)
async def list_publishing_history(
    status_filter: PublishingStatus | None = Query(None, alias="status"),
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[PublishingLog]:
    """Lists publishing execution history logs with optional status filtering."""
    service = PublishingPipelineService(session)
    return await service.list_history(status_filter=status_filter, skip=skip, limit=limit)
