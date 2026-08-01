"""
Content Cleaning Engine Pydantic Schemas.
"""

from pydantic import BaseModel, Field


class CleanContentRequest(BaseModel):
    """Schema for content cleaning request."""

    raw_content: str = Field(min_length=1, description="Raw HTML or text content to clean")
    remove_ads: bool = Field(default=True, description="Filter out advertisement blocks")
    remove_cookies: bool = Field(default=True, description="Filter out cookie notices and popups")
    dedupe_paragraphs: bool = Field(default=True, description="Remove duplicate/repeat paragraphs")


class CleanedContentResponse(BaseModel):
    """Structured cleaned text response DTO."""

    clean_text: str
    original_character_count: int
    cleaned_character_count: int
    word_count: int
    removed_paragraphs_count: int
