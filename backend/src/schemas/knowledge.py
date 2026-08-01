"""
Knowledge Engine Pydantic Validation Schemas.
"""

from datetime import datetime
from typing import Any
import uuid
from pydantic import BaseModel, ConfigDict, Field


class ArticleInput(BaseModel):
    """Input article payload for knowledge extraction & synthesis."""

    url: str = Field(description="Canonical source URL")
    title: str = Field(default="Untitled Source")
    content: str = Field(description="Clean body text of source article")
    trust_score: float = Field(default=0.5, ge=0.0, le=1.0)


class KnowledgeMergeRequest(BaseModel):
    """Request payload for merging multiple articles into structured knowledge base."""

    topic_query: str = Field(min_length=2, max_length=500, description="Topic name / query")
    articles: list[ArticleInput] = Field(min_length=1, description="List of source articles to merge")


class FactItem(BaseModel):
    """Extracted verified fact DTO."""

    statement: str
    source_url: str
    trust_score: float


class StatisticItem(BaseModel):
    """Extracted numeric/statistical data point DTO."""

    metric: str
    value: str
    context: str
    source_url: str


class TipItem(BaseModel):
    """Extracted actionable tip or recommendation DTO."""

    tip: str
    source_url: str


class GovGuidelineItem(BaseModel):
    """Extracted government circular or policy guideline DTO."""

    title: str
    details: str
    source_url: str


class HelplineItem(BaseModel):
    """Extracted helpline contact or support portal DTO."""

    name: str
    contact: str
    source_url: str


class ReferenceItem(BaseModel):
    """Extracted source citation reference DTO."""

    title: str
    url: str
    trust_score: float


class ExtractedKnowledgeResponse(BaseModel):
    """Structured Knowledge Base Response DTO."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    topic_query: str
    total_sources_merged: int
    facts: list[FactItem] = []
    statistics: list[StatisticItem] = []
    tips: list[TipItem] = []
    gov_guidelines: list[GovGuidelineItem] = []
    helplines: list[HelplineItem] = []
    references: list[ReferenceItem] = []
    created_at: datetime
