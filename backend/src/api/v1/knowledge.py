"""
Knowledge Engine REST API Controllers.
"""

from typing import Sequence
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.models.knowledge import KnowledgeBase
from backend.src.schemas.knowledge import ExtractedKnowledgeResponse, KnowledgeMergeRequest
from backend.src.services.knowledge_service import KnowledgeService

router = APIRouter(prefix="/knowledge", tags=["Knowledge Engine"])


@router.post(
    "/extract",
    response_model=ExtractedKnowledgeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Merge articles and extract structured facts, statistics, guidelines, and helplines",
)
async def extract_knowledge(
    req: KnowledgeMergeRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> KnowledgeBase:
    """Synthesizes multiple source articles to extract ground-truth facts, statistics, actionable tips, government guidelines, and helplines."""
    service = KnowledgeService(session)
    return await service.extract_and_save(req)


@router.get(
    "/bases",
    response_model=list[ExtractedKnowledgeResponse],
    summary="List saved knowledge base records",
)
async def list_knowledge_bases(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[KnowledgeBase]:
    """Lists saved KnowledgeBase entities."""
    service = KnowledgeService(session)
    return await service.list_knowledge_bases(skip=skip, limit=limit)


@router.get(
    "/bases/{kb_id}",
    response_model=ExtractedKnowledgeResponse,
    summary="Get single knowledge base record by ID",
)
async def get_knowledge_base(
    kb_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> KnowledgeBase:
    """Retrieves single KnowledgeBase record containing ground-truth extracted items."""
    service = KnowledgeService(session)
    return await service.get_knowledge_base(kb_id)
