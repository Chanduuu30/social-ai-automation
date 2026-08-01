"""
Unit Test Suite for Module 18: Dashboard APIs.

Tests Analytics aggregation, Post Approval Queue state transitions,
System Audit Logs, and System Settings updates.
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.src.models.base import Base
from backend.src.models.dashboard import PostApprovalStatus
from backend.src.schemas.dashboard import (
    PostApprovalRequest,
    PostCreateRequest,
    SystemSettingUpdate,
)
from backend.src.services.dashboard_service import DashboardService


@pytest_asyncio.fixture
async def async_session():
    """Provides an isolated in-memory SQLite AsyncSession for testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_dashboard_analytics_overview(async_session: AsyncSession) -> None:
    """Verifies DashboardService analytics overview metrics calculation."""
    service = DashboardService(async_session)
    analytics = await service.get_analytics_overview()

    assert analytics.total_workflows >= 0
    assert analytics.active_schedulers == 3
    assert analytics.pending_approvals >= 0
    assert analytics.approved_posts >= 0


@pytest.mark.asyncio
async def test_post_approval_queue_workflow(async_session: AsyncSession) -> None:
    """Verifies creating a post, listing pending queue, and approving/rejecting post items."""
    service = DashboardService(async_session)

    # 1. Create a pending post item
    post_req = PostCreateRequest(
        topic="Government Solar Subsidy 2026",
        caption_text="Apply for 40% solar roof subsidy. #SolarEnergy",
        translated_text="40% సోలార్ సబ్సిడీ పొందండి. #SolarEnergy",
        image_prompt="Solar panel rooftop high quality digital art --ar 4:5",
        platform="INSTAGRAM",
        style="GOVERNMENT_AWARENESS",
    )
    post = await service.create_post(post_req)
    assert post.id is not None
    assert post.status == PostApprovalStatus.PENDING_APPROVAL

    # 2. List pending posts
    pending_posts = await service.list_posts(status_filter=PostApprovalStatus.PENDING_APPROVAL)
    assert any(p.id == post.id for p in pending_posts)

    # 3. Approve post item
    approval_req = PostApprovalRequest(
        post_id=post.id,
        status=PostApprovalStatus.APPROVED,
    )
    approved_post = await service.update_post_approval(approval_req)
    assert approved_post.status == PostApprovalStatus.APPROVED

    # 4. Reject post item testing
    reject_post_req = PostCreateRequest(
        topic="Unverified Rumor Statement",
        caption_text="Unverified claim caption.",
        platform="TWITTER",
    )
    unverified_post = await service.create_post(reject_post_req)

    rejection_req = PostApprovalRequest(
        post_id=unverified_post.id,
        status=PostApprovalStatus.REJECTED,
        rejection_reason="Failed fact verification confidence threshold.",
    )
    rejected_post = await service.update_post_approval(rejection_req)
    assert rejected_post.status == PostApprovalStatus.REJECTED
    assert "Failed fact verification" in rejected_post.rejection_reason


@pytest.mark.asyncio
async def test_system_logs_and_settings(async_session: AsyncSession) -> None:
    """Verifies creation and listing of system audit logs and key-value settings."""
    service = DashboardService(async_session)

    # Test Audit Logs
    log = await service.create_log(
        level="INFO",
        module="SchedulerEngine",
        message="Daily research workflow triggered successfully.",
        details={"workflow_id": "wf_123"},
    )
    assert log.id is not None

    logs = await service.list_logs()
    assert any(l.id == log.id for l in logs)

    # Test Settings
    setting_req = SystemSettingUpdate(
        key="OLLAMA_DEFAULT_MODEL",
        value="gemma3",
        description="Default Ollama inference model identifier",
    )
    setting = await service.update_setting(setting_req)
    assert setting.key == "OLLAMA_DEFAULT_MODEL"
    assert setting.value == "gemma3"

    all_settings = await service.list_settings()
    assert any(s.key == "OLLAMA_DEFAULT_MODEL" for s in all_settings)
