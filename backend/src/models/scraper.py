"""
Scraper Engine ORM Models.

Stores scraped web articles, PDF documents, RSS items, extracted metadata, images, and full text.
"""

from datetime import datetime
from enum import Enum as PyEnum
import uuid
from sqlalchemy import DateTime, Enum, String, Text, JSON
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, SoftDeleteMixin, utc_now

# Multi-dialect JSON column type
JSON_TYPE = JSON().with_variant(JSONB, "postgresql")


class ContentType(str, PyEnum):
    """Categorized scraped document types."""

    HTML = "HTML"
    RSS = "RSS"
    PDF = "PDF"
    DYNAMIC = "DYNAMIC"


class ScrapedContent(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Scraped content entity storing extracted document details."""

    url: Mapped[str] = mapped_column(String(2048), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    author: Mapped[str | None] = mapped_column(String(255), nullable=True)
    published_date: Mapped[str | None] = mapped_column(String(100), nullable=True)
    
    content_type: Mapped[ContentType] = mapped_column(
        Enum(ContentType), default=ContentType.HTML, nullable=False
    )
    language: Mapped[str] = mapped_column(String(10), default="en", nullable=False)
    
    content: Mapped[str] = mapped_column(Text, nullable=False)
    images: Mapped[list] = mapped_column(JSON_TYPE, nullable=False, default=list)
    metadata_json: Mapped[dict] = mapped_column(JSON_TYPE, nullable=False, default=dict)
