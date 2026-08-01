"""
Dashboard APIs Pydantic Validation Schemas.
"""

from datetime import datetime
from typing import Any
import uuid
from pydantic import BaseModel, ConfigDict, Field
from backend.src.models.dashboard import PostApprovalStatus


class PostCreateRequest(BaseModel):
    """Payload to submit a post to the approval queue."""

    topic: str = Field(min_length=1)
    caption_text: str = Field(min_length=1)
    translated_text: str | None = None
    image_prompt: str | None = None
    platform: str = "INSTAGRAM"
    style: str = "PROFESSIONAL"


class PostApprovalRequest(BaseModel):
    """Payload to approve or reject a post item."""

    post_id: uuid.UUID
    status: PostApprovalStatus = Field(description="APPROVED or REJECTED")
    rejection_reason: str | None = None


class PostItemResponse(BaseModel):
    """DTO for post items in the approval queue."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    topic: str
    caption_text: str
    translated_text: str | None = None
    image_prompt: str | None = None
    platform: str
    style: str
    status: PostApprovalStatus
    rejection_reason: str | None = None
    created_at: datetime


class AnalyticsOverviewResponse(BaseModel):
    """Dashboard overall system metrics overview."""

    total_workflows: int = 0
    active_schedulers: int = 0
    total_knowledge_bases: int = 0
    pending_approvals: int = 0
    approved_posts: int = 0
    published_posts: int = 0
    rejected_posts: int = 0
    total_researches: int = 0


class SystemLogResponse(BaseModel):
    """DTO for system execution logs."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    level: str
    module: str
    message: str
    details_json: dict[str, Any] = {}
    created_at: datetime


class SystemSettingResponse(BaseModel):
    """DTO for system settings."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    key: str
    value: str
    description: str | None = None
    is_secret: bool = False
    updated_at: datetime


class SystemSettingUpdate(BaseModel):
    """Payload for updating a system configuration setting."""

    key: str
    value: str
    description: str | None = None
