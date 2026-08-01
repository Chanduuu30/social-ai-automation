"""
Publishing Engine Pydantic Schemas.
"""

from datetime import datetime
from typing import Any
import uuid
from pydantic import BaseModel, ConfigDict, Field
from backend.src.models.publishing import PublishingStatus


class PublishingItemPayload(BaseModel):
    """Payload container for content dispatched to platform publishers."""

    post_id: uuid.UUID
    platform: str = Field(description="INSTAGRAM, FACEBOOK, LINKEDIN, TWITTER")
    topic: str
    caption_text: str
    translated_text: str | None = None
    image_prompt: str | None = None
    scheduled_at: datetime | None = None
    max_retries: int = 3


class PublishResult(BaseModel):
    """Execution result returned by social platform publishers."""

    success: bool
    platform: str
    external_post_id: str | None = None
    error_message: str | None = None
    attempts_taken: int = 1
    published_at: datetime | None = None


class PublishingLogResponse(BaseModel):
    """DTO for publishing execution history."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    post_id: uuid.UUID
    platform: str
    status: PublishingStatus
    attempts: int
    max_retries: int
    scheduled_at: datetime | None = None
    published_at: datetime | None = None
    external_post_id: str | None = None
    error_message: str | None = None
    created_at: datetime
