"""
Fact Verification Engine ORM Models.

Stores verified facts, rejection statuses, confidence levels (High, Medium, Low),
corroborating sources, and audit traces.
"""

from datetime import datetime
from enum import Enum as PyEnum
import uuid
from sqlalchemy import DateTime, Enum, Float, String, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, SoftDeleteMixin, utc_now

# Multi-dialect JSON column type
JSON_TYPE = JSON().with_variant(JSONB, "postgresql")


class ConfidenceLevel(str, PyEnum):
    """Fact verification confidence level classification."""

    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class VerificationStatus(str, PyEnum):
    """Fact verification outcome status."""

    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"
    UNVERIFIED = "UNVERIFIED"


class FactVerificationRecord(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Fact verification record storing cross-referencing audit details."""

    statement: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    status: Mapped[VerificationStatus] = mapped_column(
        Enum(VerificationStatus), default=VerificationStatus.UNVERIFIED, nullable=False, index=True
    )
    confidence_level: Mapped[ConfidenceLevel] = mapped_column(
        Enum(ConfidenceLevel), default=ConfidenceLevel.LOW, nullable=False, index=True
    )
    verification_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    supporting_sources: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    opposing_sources: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    metadata_json: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)
