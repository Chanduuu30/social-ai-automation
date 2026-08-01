"""
Scraper Engine Pydantic Validation Schemas.
"""

from datetime import datetime
from typing import Any
import uuid
from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from backend.src.models.scraper import ContentType


class ScrapeRequest(BaseModel):
    """Schema for requesting web page or document scraping."""

    url: str = Field(description="Target URL (HTML, RSS, PDF, or Dynamic page)")
    is_dynamic: bool = Field(default=False, description="Enable dynamic JavaScript rendering engine")
    extract_images: bool = Field(default=True, description="Extract image URLs from document body")


class ScrapedArticleResponse(BaseModel):
    """Structured scraped article & metadata DTO."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    url: str
    title: str
    author: str | None
    published_date: str | None
    content_type: ContentType
    language: str
    content: str
    images: list[str] = []
    metadata_json: dict[str, Any] = {}
    created_at: datetime
