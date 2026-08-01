"""
Knowledge Engine Business Logic Service Layer.
"""

from typing import Sequence
import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.knowledge.extractor import KnowledgeExtractorEngine
from backend.src.models.knowledge import KnowledgeBase
from backend.src.repositories.knowledge import KnowledgeBaseRepository
from backend.src.schemas.knowledge import ExtractedKnowledgeResponse, KnowledgeMergeRequest


class KnowledgeService:
    """Service managing factual knowledge extraction, article synthesis, and database storage."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = KnowledgeBaseRepository(session)
        self.engine = KnowledgeExtractorEngine()

    async def extract_and_save(self, req: KnowledgeMergeRequest) -> KnowledgeBase:
        """Merges source articles, extracts structured facts/statistics/helplines, and saves DB entity."""
        knowledge_dict = self.engine.extract_knowledge(req.topic_query, req.articles)

        kb_obj = KnowledgeBase(
            topic_query=req.topic_query,
            total_sources_merged=len(req.articles),
            facts=knowledge_dict["facts"],
            statistics=knowledge_dict["statistics"],
            tips=knowledge_dict["tips"],
            gov_guidelines=knowledge_dict["gov_guidelines"],
            helplines=knowledge_dict["helplines"],
            references=knowledge_dict["references"],
        )
        return await self.repo.create(kb_obj)

    async def list_knowledge_bases(self, skip: int = 0, limit: int = 100) -> Sequence[KnowledgeBase]:
        """Lists saved knowledge base records."""
        return await self.repo.get_multi(skip=skip, limit=limit)

    async def get_knowledge_base(self, kb_id: uuid.UUID) -> KnowledgeBase:
        """Retrieves a single KnowledgeBase by ID."""
        kb = await self.repo.get_by_id(kb_id)
        if not kb:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Knowledge base '{kb_id}' not found.",
            )
        return kb
