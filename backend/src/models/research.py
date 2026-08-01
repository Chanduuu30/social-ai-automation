"""
Research Engine ORM Models.

Stores research queries, aggregated multi-source materials, trust scores, and verification flags.
"""

from datetime import datetime
from enum import Enum as PyEnum
import uuid
from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, SoftDeleteMixin, utc_now

# Multi-dialect JSON column type
JSON_TYPE = JSON().with_variant(JSONB, "postgresql")


class SourceType(str, PyEnum):
    """Categorized source types for information retrieval."""

    GOVERNMENT = "GOVERNMENT"
    OFFICIAL_ORG = "OFFICIAL_ORG"
    WIKIPEDIA = "WIKIPEDIA"
    RSS_FEED = "RSS_FEED"
    NEWS = "NEWS"
    BLOG = "BLOG"
    DUCKDUCKGO = "DUCKDUCKGO"


class ResearchTopic(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Research topic query definition."""

    query: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    target_languages: Mapped[dict] = mapped_column(JSON_TYPE, default=lambda: ["en", "te"], nullable=False)

    sources: Mapped[list["ResearchSource"]] = relationship(
        "ResearchSource", back_populates="topic", cascade="all, delete-orphan", lazy="selectin"
    )


class ResearchSource(Base, UUIDMixin, TimestampMixin):
    """Collected research source item with trust score rating."""

    topic_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("research_topic.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url: Mapped[str] = mapped_column(String(2048), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    source_type: Mapped[SourceType] = mapped_column(
        Enum(SourceType), default=SourceType.DUCKDUCKGO, nullable=False, index=True
    )
    trust_score: Mapped[float] = mapped_column(Float, default=0.5, nullable=False, index=True)
    is_verified: Mapped[bool] = mapped_column(default=False, nullable=False)
    
    raw_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)

    topic: Mapped[ResearchTopic] = relationship("ResearchTopic", back_populates="sources")
