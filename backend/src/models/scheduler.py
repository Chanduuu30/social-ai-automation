"""
Scheduler Engine ORM Models.

Stores scheduled jobs, schedule frequencies (Daily, Weekly, Monthly, Cron, Manual),
and per-run execution logs.
"""

from datetime import datetime
from enum import Enum as PyEnum
import uuid
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, SoftDeleteMixin, utc_now

# Multi-dialect JSON column type
JSON_TYPE = JSON().with_variant(JSONB, "postgresql")


class ScheduleType(str, PyEnum):
    """Schedule recurrence frequency types."""

    DAILY = "DAILY"
    WEEKLY = "WEEKLY"
    MONTHLY = "MONTHLY"
    CRON = "CRON"
    MANUAL = "MANUAL"


class JobStatus(str, PyEnum):
    """Scheduled job status enum."""

    ACTIVE = "ACTIVE"
    PAUSED = "PAUSED"
    RUNNING = "RUNNING"
    FAILED = "FAILED"


class ScheduledJob(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Scheduled Job Definition storing workflow mapping, triggers, and parameters."""

    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    workflow_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workflow_definition.id", ondelete="CASCADE"), nullable=False, index=True
    )
    
    schedule_type: Mapped[ScheduleType] = mapped_column(
        Enum(ScheduleType), default=ScheduleType.DAILY, nullable=False
    )
    cron_expression: Mapped[str | None] = mapped_column(String(100), nullable=True)
    hour: Mapped[int] = mapped_column(Integer, default=9, nullable=False)
    minute: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    day_of_week: Mapped[str | None] = mapped_column(String(20), nullable=True)  # e.g., 'mon', 'tue'
    day_of_month: Mapped[int | None] = mapped_column(Integer, nullable=True)   # 1-31

    status: Mapped[JobStatus] = mapped_column(
        Enum(JobStatus), default=JobStatus.ACTIVE, nullable=False, index=True
    )
    max_retries: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    payload_context: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)

    last_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    next_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    workflow: Mapped["WorkflowDefinition"] = relationship("WorkflowDefinition", lazy="selectin")  # type: ignore # noqa: F821
    logs: Mapped[list["JobExecutionLog"]] = relationship(
        "JobExecutionLog", back_populates="job", cascade="all, delete-orphan", lazy="selectin"
    )


class JobExecutionLog(Base, UUIDMixin):
    """Execution audit trail for a scheduled job run."""

    job_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("scheduled_job.id", ondelete="CASCADE"), nullable=False, index=True
    )
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attempt_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    job: Mapped[ScheduledJob] = relationship("ScheduledJob", back_populates="logs")
