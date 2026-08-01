"""
Knowledge Engine ORM Models.

Stores extracted factual knowledge bases, statistics, government guidelines,
helplines, actionable tips, and reference citations merged from multiple sources.
"""

from datetime import datetime
import uuid
from sqlalchemy import DateTime, ForeignKey, String, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, SoftDeleteMixin, utc_now

# Multi-dialect JSON column type
JSON_TYPE = JSON().with_variant(JSONB, "postgresql")


class KnowledgeBase(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Knowledge base record storing merged factual information."""

    topic_query: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    total_sources_merged: Mapped[int] = mapped_column(default=0, nullable=False)

    facts: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    statistics: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    tips: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    gov_guidelines: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    helplines: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    references: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    
    metadata_json: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)
