"""
Scraper Engine REST API Controllers.
"""

from typing import Sequence
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.models.scraper import ScrapedContent
from backend.src.schemas.scraper import ScrapedArticleResponse, ScrapeRequest
from backend.src.services.scraper_service import ScraperService

router = APIRouter(prefix="/scraper", tags=["Scraper Engine"])


@router.post(
    "/scrape",
    response_model=ScrapedArticleResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Scrape web page, RSS feed, or PDF document",
)
async def scrape_content(
    req: ScrapeRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> ScrapedContent:
    """Extracts title, author, published date, main body text, images, and language across HTML, RSS, PDF, and Dynamic sources."""
    service = ScraperService(session)
    return await service.scrape_and_save(req)


@router.get(
    "/contents",
    response_model=list[ScrapedArticleResponse],
    summary="List all scraped contents",
)
async def list_contents(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[ScrapedContent]:
    """Lists saved scraped content entities."""
    service = ScraperService(session)
    return await service.list_scraped_contents(skip=skip, limit=limit)


@router.get(
    "/contents/{content_id}",
    response_model=ScrapedArticleResponse,
    summary="Get scraped content by ID",
)
async def get_content(
    content_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> ScrapedContent:
    """Retrieves single scraped document record."""
    service = ScraperService(session)
    return await service.get_scraped_content(content_id)
