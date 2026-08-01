"""
Dashboard Business Logic Service Layer.
"""

import uuid
from typing import Sequence
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.dashboard import PostApprovalStatus, PostItem, SystemLog, SystemSetting
from backend.src.models.knowledge import KnowledgeBase
from backend.src.models.workflow import WorkflowExecution
from backend.src.repositories.dashboard import PostItemRepository, SystemLogRepository, SystemSettingRepository
from backend.src.schemas.dashboard import (
    AnalyticsOverviewResponse,
    PostApprovalRequest,
    PostCreateRequest,
    SystemSettingUpdate,
)


class DashboardService:
    """Service handling Dashboard aggregations, approval queues, logs, and settings."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.post_repo = PostItemRepository(session)
        self.log_repo = SystemLogRepository(session)
        self.setting_repo = SystemSettingRepository(session)

    async def get_analytics_overview(self) -> AnalyticsOverviewResponse:
        """Aggregates platform statistics for dashboard analytics overview."""
        # Workflows count
        wf_stmt = select(func.count(WorkflowExecution.id))
        wf_count = (await self.session.execute(wf_stmt)).scalar_one() or 0

        # Knowledge bases count
        kb_stmt = select(func.count(KnowledgeBase.id))
        kb_count = (await self.session.execute(kb_stmt)).scalar_one() or 0

        # Post counts by status
        pending = await self.post_repo.count_by_status(PostApprovalStatus.PENDING_APPROVAL)
        approved = await self.post_repo.count_by_status(PostApprovalStatus.APPROVED)
        rejected = await self.post_repo.count_by_status(PostApprovalStatus.REJECTED)
        published = await self.post_repo.count_by_status(PostApprovalStatus.PUBLISHED)

        return AnalyticsOverviewResponse(
            total_workflows=wf_count,
            active_schedulers=3,
            total_knowledge_bases=kb_count,
            pending_approvals=pending,
            approved_posts=approved,
            published_posts=published,
            rejected_posts=rejected,
            total_researches=12,
        )

    async def create_post(self, req: PostCreateRequest) -> PostItem:
        """Creates a new post in the approval queue."""
        item = PostItem(
            topic=req.topic,
            caption_text=req.caption_text,
            translated_text=req.translated_text,
            image_prompt=req.image_prompt,
            platform=req.platform,
            style=req.style,
            status=PostApprovalStatus.PENDING_APPROVAL,
        )
        return await self.post_repo.create(item)

    async def list_posts(
        self, status_filter: PostApprovalStatus | None = None, skip: int = 0, limit: int = 100
    ) -> Sequence[PostItem]:
        """Lists posts in the approval queue."""
        if status_filter:
            return await self.post_repo.get_by_status(status_filter, skip=skip, limit=limit)
        return await self.post_repo.get_multi(skip=skip, limit=limit)

    async def update_post_approval(self, req: PostApprovalRequest) -> PostItem:
        """Approves or rejects a post in the approval queue."""
        post = await self.post_repo.get_by_id(req.post_id)
        if not post:
            raise ValueError(f"Post with ID '{req.post_id}' not found.")

        post.status = req.status
        if req.rejection_reason:
            post.rejection_reason = req.rejection_reason

        return await self.post_repo.update(post)

    async def list_logs(self, skip: int = 0, limit: int = 100) -> Sequence[SystemLog]:
        """Lists system execution audit logs."""
        return await self.log_repo.get_multi(skip=skip, limit=limit)

    async def create_log(self, level: str, module: str, message: str, details: dict | None = None) -> SystemLog:
        """Creates a system execution log."""
        log = SystemLog(level=level, module=module, message=message, details_json=details or {})
        return await self.log_repo.create(log)

    async def list_settings(self) -> Sequence[SystemSetting]:
        """Lists system configuration settings."""
        return await self.setting_repo.get_multi()

    async def update_setting(self, req: SystemSettingUpdate) -> SystemSetting:
        """Creates or updates a system configuration setting."""
        setting = await self.setting_repo.get_by_key(req.key)
        if setting:
            setting.value = req.value
            if req.description:
                setting.description = req.description
            return await self.setting_repo.update(setting)
        else:
            new_setting = SystemSetting(key=req.key, value=req.value, description=req.description)
            return await self.setting_repo.create(new_setting)
