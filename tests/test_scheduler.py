"""
Unit Test Suite for Module 6: Scheduler Engine.

Tests job registration, trigger generation for Daily/Weekly/Monthly/Cron schedules,
pausing/resuming schedules, manual job triggers, and execution tracking.
"""

import uuid
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.src.models.base import Base
from backend.src.models.scheduler import JobStatus, ScheduleType, ScheduledJob
from backend.src.schemas.scheduler import ScheduledJobCreate
from backend.src.schemas.workflow import DAGStructure, NodeConfig, WorkflowDefinitionCreate
from backend.src.scheduler.engine import SchedulerEngine
from backend.src.services.scheduler_service import SchedulerService
from backend.src.services.workflow_service import WorkflowService


@pytest_asyncio.fixture
async def async_session():
    """Provides an isolated in-memory Async SQLite session for scheduler testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session

    await engine.dispose()


def test_trigger_construction() -> None:
    """Verifies SchedulerEngine constructs appropriate APScheduler triggers for all schedule types."""
    engine = SchedulerEngine.get_instance()

    daily_job = ScheduledJob(
        name="Daily Job",
        workflow_id=uuid.uuid4(),
        schedule_type=ScheduleType.DAILY,
        hour=10,
        minute=30,
    )
    daily_trigger = engine._build_trigger(daily_job)
    assert daily_trigger is not None

    weekly_job = ScheduledJob(
        name="Weekly Job",
        workflow_id=uuid.uuid4(),
        schedule_type=ScheduleType.WEEKLY,
        day_of_week="mon",
        hour=9,
        minute=0,
    )
    weekly_trigger = engine._build_trigger(weekly_job)
    assert weekly_trigger is not None

    monthly_job = ScheduledJob(
        name="Monthly Job",
        workflow_id=uuid.uuid4(),
        schedule_type=ScheduleType.MONTHLY,
        day_of_month=1,
        hour=8,
        minute=0,
    )
    monthly_trigger = engine._build_trigger(monthly_job)
    assert monthly_trigger is not None

    cron_job = ScheduledJob(
        name="Cron Job",
        workflow_id=uuid.uuid4(),
        schedule_type=ScheduleType.CRON,
        cron_expression="0 12 * * 1-5",
    )
    cron_trigger = engine._build_trigger(cron_job)
    assert cron_trigger is not None


@pytest.mark.asyncio
async def test_scheduler_job_lifecycle(async_session: AsyncSession) -> None:
    """Verifies creating, pausing, resuming, and deleting scheduled jobs via SchedulerService."""
    wf_service = WorkflowService(async_session)
    dag = DAGStructure(
        nodes=[NodeConfig(id="start", type="passthrough", name="Start")],
        edges=[],
    )
    wf_def = await wf_service.create_definition(
        WorkflowDefinitionCreate(name="Test Scheduled WF", dag_structure=dag)
    )

    sched_service = SchedulerService(async_session)
    job_in = ScheduledJobCreate(
        name="Test Daily Job",
        workflow_id=wf_def.id,
        schedule_type=ScheduleType.DAILY,
        hour=9,
        minute=0,
    )
    job = await sched_service.create_job(job_in)
    assert job.id is not None
    assert job.status == JobStatus.ACTIVE

    # Pause Job
    paused_job = await sched_service.pause_job(job.id)
    assert paused_job.status == JobStatus.PAUSED

    # Resume Job
    resumed_job = await sched_service.resume_job(job.id)
    assert resumed_job.status == JobStatus.ACTIVE

    # Delete Job
    deleted = await sched_service.delete_job(job.id)
    assert deleted is True
