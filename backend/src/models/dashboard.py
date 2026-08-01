"""
Dashboard APIs ORM Models for Posts Approval Queue, System Logs, and Settings.
"""

from datetime import datetime
from enum import Enum as PyEnum
import uuid
from sqlalchemy import DateTime, Enum, String, Text, JSON, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, utc_now

JSON_TYPE = JSON().with_variant(JSONB, "postgresql")


class PostApprovalStatus(str, PyEnum):
    """Post approval workflow status."""

    PENDING_APPROVAL = "PENDING_APPROVAL"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PUBLISHED = "PUBLISHED"


class PostItem(Base, UUIDMixin, TimestampMixin):
    """Social Media Post entity in Approval Queue."""

    topic: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    caption_text: Mapped[str] = mapped_column(Text, nullable=False)
    translated_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    platform: Mapped[str] = mapped_column(String(50), nullable=False, default="INSTAGRAM")
    style: Mapped[str] = mapped_column(String(50), nullable=False, default="PROFESSIONAL")
    status: Mapped[PostApprovalStatus] = mapped_column(
        Enum(PostApprovalStatus), default=PostApprovalStatus.PENDING_APPROVAL, nullable=False, index=True
    )
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)


class SystemLog(Base, UUIDMixin, TimestampMixin):
    """System Audit and Process Execution Log entity."""

    level: Mapped[str] = mapped_column(String(20), nullable=False, default="INFO", index=True)
    module: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    details_json: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)


class SystemSetting(Base, UUIDMixin, TimestampMixin):
    """System Configuration Key-Value Setting entity."""

    key: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_secret: Mapped[bool] = mapped_column(Boolean, default=False)
