"""
AI Image Prompt Generator Pydantic Validation Schemas.
"""

from enum import Enum
from typing import Any
from pydantic import BaseModel, Field


class ImageFormat(str, Enum):
    """Supported visual layout formats."""

    POSTER = "POSTER"
    CAROUSEL = "CAROUSEL"
    INSTAGRAM = "INSTAGRAM"
    FACEBOOK = "FACEBOOK"
    AWARENESS_CAMPAIGN = "AWARENESS_CAMPAIGN"


class ImageStyle(str, Enum):
    """Supported render style mediums."""

    PHOTOREALISTIC = "PHOTOREALISTIC"
    DIGITAL_ART_3D = "DIGITAL_ART_3D"
    MINIMALIST_VECTOR = "MINIMALIST_VECTOR"
    EDITORIAL_INFOGRAPHIC = "EDITORIAL_INFOGRAPHIC"


class ImagePromptRequest(BaseModel):
    """Request payload for generating AI image prompts."""

    topic: str = Field(min_length=3, description="Visual topic or campaign title")
    format: ImageFormat = Field(default=ImageFormat.INSTAGRAM)
    style: ImageStyle = Field(default=ImageStyle.DIGITAL_ART_3D)
    color_palette: list[str] = Field(default_factory=list, description="Target color accents")
    aspect_ratio_override: str | None = Field(default=None, description="Optional aspect ratio tag (e.g. '--ar 1:1')")


class CarouselPromptRequest(BaseModel):
    """Request payload for multi-slide carousel visual prompts."""

    topic: str = Field(min_length=3)
    slide_count: int = Field(default=4, ge=2, le=10)
    style: ImageStyle = Field(default=ImageStyle.DIGITAL_ART_3D)


class SinglePromptResponse(BaseModel):
    """Structured AI Image Prompt Response DTO."""

    format: ImageFormat
    style: ImageStyle
    aspect_ratio: str
    positive_prompt: str
    negative_prompt: str
    lighting_and_color: str
    composition_notes: str


class CarouselPromptResponse(BaseModel):
    """Batch Carousel AI Image Prompt Response."""

    topic: str
    total_slides: int
    slides: list[SinglePromptResponse]
