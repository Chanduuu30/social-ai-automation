"""
AI Engine Pydantic Validation Schemas.
"""

from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class AIPromptRequest(BaseModel):
    """Schema for executing AI inference via Ollama + Gemma 3."""

    prompt_template_name: str = Field(default="custom", description="Template key or 'custom'")
    prompt: str = Field(description="Raw user prompt or custom prompt string")
    system_prompt: str | None = Field(default=None, description="Optional system instruction override")
    parameters: dict[str, Any] = Field(default_factory=dict, description="Template substitution variables")
    model: str = Field(default="gemma3", description="Ollama model identifier tag")
    temperature: float = Field(default=0.7, ge=0.0, le=1.0)
    response_format: str = Field(default="text", description="'text' or 'json'")


class AIInferenceResponse(BaseModel):
    """Structured AI Model Inference Output DTO."""

    model: str
    completion_text: str
    parsed_json: dict[str, Any] | None = None
    latency_ms: float
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
