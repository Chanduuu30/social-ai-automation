"""
Scheduler Engine Pydantic Validation Schemas.
"""

from datetime import datetime
from typing import Any
import uuid
from pydantic import BaseModel, ConfigDict, Field
from backend.src.models.scheduler import JobStatus, ScheduleType


class ScheduledJobCreate(BaseModel):
    """Schema for creating a new scheduled workflow job."""

    name: str = Field(min_length=1, max_length=255)
    workflow_id: uuid.UUID
    schedule_type: ScheduleType = Field(default=ScheduleType.DAILY)
    hour: int = Field(default=9, ge=0, le=23)
    minute: int = Field(default=0, ge=0, le=59)
    day_of_week: str | None = Field(default=None, description="Mon-Sun or 0-6 for WEEKLY")
    day_of_month: int | None = Field(default=None, ge=1, le=31, description="1-31 for MONTHLY")
    cron_expression: str | None = Field(default=None, description="Custom cron expression")
    max_retries: int = Field(default=3, ge=0)
    payload_context: dict[str, Any] = Field(default_factory=dict)


class JobLogResponse(BaseModel):
    """Schema for scheduled job run log audit entries."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    job_id: uuid.UUID
    status: str
    executed_at: datetime
    duration_ms: int
    attempt_count: int
    error_message: str | None


class ScheduledJobResponse(BaseModel):
    """Schema for scheduled job definition response."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    workflow_id: uuid.UUID
    schedule_type: ScheduleType
    hour: int
    minute: int
    day_of_week: str | None
    day_of_month: int | None
    cron_expression: str | None
    status: JobStatus
    max_retries: int
    payload_context: dict[str, Any]
    last_run_at: datetime | None
    next_run_at: datetime | None
    created_at: datetime
    updated_at: datetime
