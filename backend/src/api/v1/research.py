"""
Research Engine REST API Controllers.
"""

from typing import Sequence
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.schemas.research import ResearchRequest, ResearchResultResponse
from backend.src.services.research_service import ResearchService

router = APIRouter(prefix="/research", tags=["Research Engine"])


@router.post(
    "/execute",
    response_model=ResearchResultResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Execute multi-source information research query",
)
async def execute_research(
    req: ResearchRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> ResearchResultResponse:
    """Collects, deduplicates, and trust-scores information across Government, Organizations, Wikipedia, RSS, News, Blogs, and Search."""
    service = ResearchService(session)
    return await service.execute_research(req)


@router.get(
    "/topics",
    summary="List all research topics",
)
async def list_topics(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
):
    """Lists executed research topics."""
    service = ResearchService(session)
    return await service.list_topics(skip=skip, limit=limit)


@router.get(
    "/topics/{topic_id}",
    response_model=ResearchResultResponse,
    summary="Get research topic results and verified sources",
)
async def get_topic(
    topic_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> ResearchResultResponse:
    """Retrieves single research topic with deduplicated sources and trust scores."""
    service = ResearchService(session)
    return await service.get_topic_result(topic_id)
