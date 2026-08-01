"""
Fact Verification Engine Pydantic Validation Schemas.
"""

from datetime import datetime
from typing import Any
import uuid
from pydantic import BaseModel, ConfigDict, Field
from backend.src.models.fact_verification import ConfidenceLevel, VerificationStatus
from backend.src.schemas.knowledge import ArticleInput


class FactVerificationRequest(BaseModel):
    """Request payload for verifying candidate fact statements against reference articles."""

    statements: list[str] = Field(min_length=1, description="List of fact statements to verify")
    reference_articles: list[ArticleInput] = Field(min_length=1, description="List of trusted reference articles")


class SupportingSourceDTO(BaseModel):
    """Supporting reference source item."""

    url: str
    title: str
    trust_score: float
    similarity_score: float


class FactVerificationItemResponse(BaseModel):
    """Detailed verification response for a single statement."""

    model_config = ConfigDict(from_attributes=True)

    statement: str
    status: VerificationStatus
    confidence_level: ConfidenceLevel
    verification_score: float
    supporting_sources: list[SupportingSourceDTO] = []
    rejection_reason: str | None = None


class BatchFactVerificationResponse(BaseModel):
    """Batch fact verification response summary."""

    total_submitted: int
    total_verified: int
    total_rejected: int
    verified_facts: list[FactVerificationItemResponse] = []
    rejected_facts: list[FactVerificationItemResponse] = []


class FactVerificationRecordResponse(BaseModel):
    """DB Record audit DTO for fact verification."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    statement: str
    status: VerificationStatus
    confidence_level: ConfidenceLevel
    verification_score: float
    supporting_sources: list[dict[str, Any]] = []
    opposing_sources: list[dict[str, Any]] = []
    rejection_reason: str | None = None
    created_at: datetime
