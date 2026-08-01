"""
Publishing Engine ORM Models for Publishing History and Status Tracking.
"""

from datetime import datetime
from enum import Enum as PyEnum
import uuid
from sqlalchemy import DateTime, Enum, Integer, String, Text, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, utc_now

JSON_TYPE = JSON().with_variant(JSONB, "postgresql")


class PublishingStatus(str, PyEnum):
    """Publishing execution status enum."""

    SCHEDULED = "SCHEDULED"
    PUBLISHING = "PUBLISHING"
    PUBLISHED = "PUBLISHED"
    FAILED = "FAILED"
    RETRYING = "RETRYING"


class PublishingLog(Base, UUIDMixin, TimestampMixin):
    """Publishing execution history entity."""

    post_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("post_item.id"), nullable=False, index=True)
    platform: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    status: Mapped[PublishingStatus] = mapped_column(
        Enum(PublishingStatus), default=PublishingStatus.SCHEDULED, nullable=False, index=True
    )
    attempts: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    max_retries: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    external_post_id: Mapped[str | None] = mapped_column(String(255), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    payload_snapshot: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)
