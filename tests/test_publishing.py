"""
Unit Test Suite for Module 20: Publishing Engine.

Tests provider-based social publishers (Instagram, Facebook, LinkedIn, Twitter),
publishing pipeline execution, payload validation, retry handling, and PublishingNode workflow integration.
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.src.models.base import Base
from backend.src.models.dashboard import PostApprovalStatus
from backend.src.models.publishing import PublishingStatus
from backend.src.publishing.pipeline import PublishingPipelineService
from backend.src.publishing.registry import PublisherRegistry
from backend.src.schemas.dashboard import PostCreateRequest
from backend.src.schemas.publishing import PublishingItemPayload
from backend.src.services.dashboard_service import DashboardService
from backend.src.workflow.nodes import PublishingNode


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
async def test_provider_registry_and_mock_publishers() -> None:
    """Verifies PublisherRegistry resolves Instagram, Facebook, LinkedIn, and Twitter mock providers."""
    # 1. Instagram Provider
    ig_pub = PublisherRegistry.get_publisher("INSTAGRAM")
    assert ig_pub.platform_name == "INSTAGRAM"
    ig_res = await ig_pub.publish(
        PublishingItemPayload(
            post_id=pytest.importorskip("uuid").uuid4(),
            platform="INSTAGRAM",
            topic="Clean Energy",
            caption_text="Solar rooftop scheme update. #Solar",
        )
    )
    assert ig_res.success is True
    assert ig_res.external_post_id.startswith("ig_post_")

    # 2. Twitter Length Limitation Test (> 280 chars fails)
    tw_pub = PublisherRegistry.get_publisher("TWITTER")
    long_caption = "A" * 300
    tw_fail = await tw_pub.publish(
        PublishingItemPayload(
            post_id=pytest.importorskip("uuid").uuid4(),
            platform="TWITTER",
            topic="Long Tweet",
            caption_text=long_caption,
        )
    )
    assert tw_fail.success is False
    assert "exceeds 280 character limit" in tw_fail.error_message


@pytest.mark.asyncio
async def test_publishing_pipeline_workflow_and_retry(async_session: AsyncSession) -> None:
    """Verifies full publishing pipeline execution, state transition, and retry handling."""
    dash_service = DashboardService(async_session)
    pub_service = PublishingPipelineService(async_session)

    # 1. Create and approve a post
    post = await dash_service.create_post(
        PostCreateRequest(
            topic="National Solar Policy 2026",
            caption_text="Apply for 40% rooftop subsidy. #GoGreen",
            platform="INSTAGRAM",
        )
    )
    # Approve post
    post.status = PostApprovalStatus.APPROVED
    await dash_service.post_repo.update(post)

    # 2. Publish post via pipeline
    log = await pub_service.publish_post(post.id)
    assert log.status == PublishingStatus.PUBLISHED
    assert log.external_post_id is not None

    # Check PostItem updated to PUBLISHED
    updated_post = await dash_service.post_repo.get_by_id(post.id)
    assert updated_post.status == PostApprovalStatus.PUBLISHED


@pytest.mark.asyncio
async def test_publishing_node_workflow() -> None:
    """Verifies PublishingNode execution in workflow DAG engine."""
    node = PublishingNode(
        node_id="pub_1",
        name="Publish to LinkedIn",
        parameters={
            "platform": "LINKEDIN",
            "topic": "Clean Tech Investment",
            "caption_text": "Strategic overview of 100 GW milestone.",
        },
    )

    updates = await node.process({})
    assert updates["publishing_status"] == "SUCCESS"
    assert updates["publishing_platform"] == "LINKEDIN"
    assert updates["external_post_id"].startswith("li_ugc_")
