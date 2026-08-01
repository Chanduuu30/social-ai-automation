"""
Caption Generator Pydantic Validation Schemas.
"""

from enum import Enum
from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class SocialPlatform(str, Enum):
    """Supported social media target platforms."""

    INSTAGRAM = "INSTAGRAM"
    FACEBOOK = "FACEBOOK"
    LINKEDIN = "LINKEDIN"
    TWITTER = "TWITTER"


class CaptionStyle(str, Enum):
    """Supported caption tone and style profiles."""

    PROFESSIONAL = "PROFESSIONAL"
    EDUCATIONAL = "EDUCATIONAL"
    GOVERNMENT_AWARENESS = "GOVERNMENT_AWARENESS"


class CaptionGenerationRequest(BaseModel):
    """Request payload for generating social media captions."""

    topic: str = Field(min_length=3, description="Topic or headline string")
    verified_facts: list[str] = Field(default_factory=list, description="Verified factual statements to include")
    platform: SocialPlatform = Field(default=SocialPlatform.INSTAGRAM)
    style: CaptionStyle = Field(default=CaptionStyle.PROFESSIONAL)
    target_language: str = Field(default="English")
    include_hashtags: bool = Field(default=True)


class MultiPlatformCaptionRequest(BaseModel):
    """Request payload for generating captions for all social platforms simultaneously."""

    topic: str = Field(min_length=3)
    verified_facts: list[str] = Field(default_factory=list)
    style: CaptionStyle = Field(default=CaptionStyle.PROFESSIONAL)
    target_language: str = Field(default="English")


class SingleCaptionResponse(BaseModel):
    """Structured caption generation response for a single platform."""

    platform: SocialPlatform
    style: CaptionStyle
    headline: str
    caption_text: str
    hashtags: list[str] = []
    call_to_action: str
    character_count: int


class MultiPlatformCaptionResponse(BaseModel):
    """Batch multi-platform caption generation response."""

    topic: str
    style: CaptionStyle
    captions: dict[SocialPlatform, SingleCaptionResponse]
