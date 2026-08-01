"""
Research Engine Pydantic Validation Schemas.
"""

from datetime import datetime
from typing import Any
import uuid
from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from backend.src.models.research import SourceType


class ResearchRequest(BaseModel):
    """Schema for requesting automated multi-source research on a topic."""

    query: str = Field(min_length=2, max_length=500, description="Topic query to research")
    description: str | None = None
    target_languages: list[str] = Field(default=["en", "te"], description="Target languages (e.g. English, Telugu)")
    rss_urls: list[str] = Field(default_factory=list, description="Optional custom RSS feed URLs")


class SourceItemResponse(BaseModel):
    """Structured research source item schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    url: str
    title: str
    summary: str | None
    source_type: SourceType
    trust_score: float = Field(ge=0.0, le=1.0)
    is_verified: bool
    metadata_json: dict[str, Any]
    created_at: datetime


class ResearchResultResponse(BaseModel):
    """Structured research topic result schema."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    query: str
    description: str | None
    target_languages: list[str]
    total_sources_found: int = 0
    average_trust_score: float = 0.0
    sources: list[SourceItemResponse] = []
    created_at: datetime
