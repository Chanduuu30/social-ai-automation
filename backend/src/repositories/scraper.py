"""
Scraper Database Repository Layer.
"""

from select import select
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.scraper import ScrapedContent
from backend.src.repositories.base import BaseRepository


class ScrapedContentRepository(BaseRepository[ScrapedContent]):
    """Repository managing ScrapedContent entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(ScrapedContent, session)

    async def get_by_url(self, url: str) -> ScrapedContent | None:
        """Retrieves previously scraped content by URL."""
        stmt = select(ScrapedContent).where(
            ScrapedContent.url == url.strip(),
            ScrapedContent.is_deleted == False,  # noqa: E712
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
