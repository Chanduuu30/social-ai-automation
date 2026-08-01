"""
Dashboard REST API Controllers for Workflows, Research, Knowledge, Posts Approval, Analytics, Settings, and Logs.
"""

from typing import Sequence
import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.dashboard import PostApprovalStatus, PostItem, SystemLog, SystemSetting
from backend.src.models.user import User
from backend.src.schemas.dashboard import (
    AnalyticsOverviewResponse,
    PostApprovalRequest,
    PostCreateRequest,
    PostItemResponse,
    SystemLogResponse,
    SystemSettingResponse,
    SystemSettingUpdate,
)
from backend.src.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard APIs"])


@router.get(
    "/overview",
    response_model=AnalyticsOverviewResponse,
    summary="Get overall dashboard analytics metrics summary",
)
async def get_dashboard_overview(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> AnalyticsOverviewResponse:
    """Returns aggregated platform metrics for total workflows, research, knowledge bases, and post approval statuses."""
    service = DashboardService(session)
    return await service.get_analytics_overview()


@router.get(
    "/analytics",
    response_model=AnalyticsOverviewResponse,
    summary="Get analytics statistics overview",
)
async def get_analytics_statistics(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> AnalyticsOverviewResponse:
    """Returns analytics statistics overview."""
    service = DashboardService(session)
    return await service.get_analytics_overview()


@router.get(
    "/posts",
    response_model=list[PostItemResponse],
    summary="List posts in approval queue",
)
async def list_approval_queue_posts(
    status_filter: PostApprovalStatus | None = Query(None, alias="status"),
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[PostItem]:
    """Lists posts in the approval queue with optional status filtering."""
    service = DashboardService(session)
    return await service.list_posts(status_filter=status_filter, skip=skip, limit=limit)


@router.post(
    "/posts",
    response_model=PostItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a new post item to the approval queue",
)
async def create_post_item(
    req: PostCreateRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> PostItem:
    """Submits a generated post item to the pending approval queue."""
    service = DashboardService(session)
    return await service.create_post(req)


@router.post(
    "/posts/approval",
    response_model=PostItemResponse,
    summary="Approve or reject a post item in the approval queue",
)
async def update_post_approval(
    req: PostApprovalRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> PostItem:
    """Updates a post item's status to APPROVED or REJECTED with optional rejection reasoning."""
    service = DashboardService(session)
    return await service.update_post_approval(req)


@router.get(
    "/logs",
    response_model=list[SystemLogResponse],
    summary="Get system audit and process execution logs",
)
async def list_system_logs(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[SystemLog]:
    """Lists system execution audit logs with pagination."""
    service = DashboardService(session)
    return await service.list_logs(skip=skip, limit=limit)


@router.get(
    "/settings",
    response_model=list[SystemSettingResponse],
    summary="List platform configuration settings",
)
async def list_system_settings(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[SystemSetting]:
    """Lists configuration settings."""
    service = DashboardService(session)
    return await service.list_settings()


@router.put(
    "/settings",
    response_model=SystemSettingResponse,
    summary="Update or create a system setting key-value pair",
)
async def update_system_setting(
    req: SystemSettingUpdate,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> SystemSetting:
    """Creates or updates a configuration setting key-value pair."""
    service = DashboardService(session)
    return await service.update_setting(req)
