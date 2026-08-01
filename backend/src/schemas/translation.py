"""
Translation Engine Pydantic Validation Schemas.
"""

from pydantic import BaseModel, Field


class TranslationRequest(BaseModel):
    """Request payload for translation services."""

    text: str = Field(min_length=1, description="Source text to translate")
    source_language: str = Field(default="English", description="Source language name")
    target_language: str = Field(default="Telugu", description="Target language name")
    preserve_hashtags: bool = Field(default=True, description="Whether to keep hashtags in English")
    preserve_formatting: bool = Field(default=True, description="Whether to keep markdown/emojis/bullet points")


class TranslationResponse(BaseModel):
    """Structured translation output response."""

    source_language: str
    target_language: str
    original_text: str
    translated_text: str
    hashtags_preserved: list[str] = []
    latency_ms: float
