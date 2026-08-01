"""
Scraper Business Logic Service Layer.
"""

from typing import Sequence
import uuid
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.scraper import ContentType, ScrapedContent
from backend.src.repositories.scraper import ScrapedContentRepository
from backend.src.schemas.scraper import ScrapedArticleResponse, ScrapeRequest
from backend.src.scraper.engine import ScraperEngine


class ScraperService:
    """Service orchestrating multi-format content extraction and persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = ScrapedContentRepository(session)
        self.engine = ScraperEngine()

    async def scrape_and_save(self, request: ScrapeRequest) -> ScrapedContent:
        """Extracts content from URL and saves/updates record in database."""
        extracted_data = await self.engine.scrape(request)

        content_type_enum = ContentType[extracted_data["content_type"]]

        existing = await self.repo.get_by_url(request.url)
        if existing:
            existing.title = extracted_data["title"]
            existing.author = extracted_data["author"]
            existing.published_date = extracted_data["published_date"]
            existing.content_type = content_type_enum
            existing.language = extracted_data["language"]
            existing.content = extracted_data["content"]
            existing.images = extracted_data["images"]
            existing.metadata_json = extracted_data["metadata"]
            return await self.repo.update(existing)

        scraped_obj = ScrapedContent(
            url=extracted_data["url"],
            title=extracted_data["title"],
            author=extracted_data["author"],
            published_date=extracted_data["published_date"],
            content_type=content_type_enum,
            language=extracted_data["language"],
            content=extracted_data["content"],
            images=extracted_data["images"],
            metadata_json=extracted_data["metadata"],
        )
        return await self.repo.create(scraped_obj)

    async def list_scraped_contents(self, skip: int = 0, limit: int = 100) -> Sequence[ScrapedContent]:
        """Lists saved scraped contents."""
        return await self.repo.get_multi(skip=skip, limit=limit)

    async def get_scraped_content(self, content_id: uuid.UUID) -> ScrapedContent:
        """Retrieves single scraped content entity by ID."""
        content = await self.repo.get_by_id(content_id)
        if not content:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Scraped content '{content_id}' not found.",
            )
        return content
