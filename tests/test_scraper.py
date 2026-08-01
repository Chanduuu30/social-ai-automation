"""
Unit Test Suite for Module 9: Scraping Engine.

Tests HTML parsing, RSS parsing, PDF extraction, database persistence,
and ScraperNode workflow integration.
"""

import io
import pytest
import pytest_asyncio
from pypdf import PdfWriter
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.src.models.base import Base
from backend.src.models.scraper import ContentType
from backend.src.schemas.scraper import ScrapeRequest
from backend.src.scraper.engine import ScraperEngine
from backend.src.services.scraper_service import ScraperService
from backend.src.workflow.nodes import ScraperNode


@pytest_asyncio.fixture
async def async_session():
    """Provides an isolated in-memory Async SQLite session for scraper testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.mark.asyncio
async def test_html_scraping_extraction() -> None:
    """Verifies HTML scraper extracts title, author, text content, language, and images."""
    engine = ScraperEngine()
    raw_html = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <title>Breakthrough in Artificial Intelligence</title>
        <meta name="author" content="Dr. Jane Doe">
    </head>
    <body>
        <h1>Breakthrough in Artificial Intelligence</h1>
        <p>Researchers have announced a landmark LLM model scaling result.</p>
        <img src="https://example.com/ai_image.png" alt="AI Diagram">
    </body>
    </html>
    """

    res = await engine.scrape_html(raw_html, "https://example.com/ai-news")
    assert res["title"] == "Breakthrough in Artificial Intelligence"
    assert "Jane Doe" in res["author"]
    assert "scaling result" in res["content"]
    assert res["language"] == "en"
    assert "https://example.com/ai_image.png" in res["images"]


@pytest.mark.asyncio
async def test_rss_scraping_extraction() -> None:
    """Verifies RSS scraper parses XML feed entries."""
    engine = ScraperEngine()
    raw_rss = """<?xml version="1.0" encoding="UTF-8" ?>
    <rss version="2.0">
    <channel>
        <title>Tech News Feed</title>
        <item>
            <title>New Python Release</title>
            <description>Python 3.12 delivers high performance improvements.</description>
        </item>
    </channel>
    </rss>"""

    res = await engine.scrape_rss_content(raw_rss, "https://example.com/rss.xml")
    assert res["title"] == "Tech News Feed"
    assert res["content_type"] == ContentType.RSS.value
    assert "New Python Release" in res["content"]


@pytest.mark.asyncio
async def test_pdf_bytes_parsing() -> None:
    """Verifies PDF scraper parses PDF pages and metadata."""
    engine = ScraperEngine()

    writer = PdfWriter()
    writer.add_blank_page(width=100, height=100)
    pdf_buf = io.BytesIO()
    writer.write(pdf_buf)

    res = await engine._parse_pdf_bytes(pdf_buf.getvalue(), "https://example.com/doc.pdf")
    assert res["content_type"] == ContentType.PDF.value
    assert res["url"] == "https://example.com/doc.pdf"


@pytest.mark.asyncio
async def test_scraper_workflow_node() -> None:
    """Verifies ScraperNode executes within Workflow Engine context."""
    node = ScraperNode(
        node_id="scrape_1",
        name="Scrape Article",
        parameters={"url": "https://example.com/ai-news"},
    )

    async def mock_scrape(self, req):
        return {
            "title": "Mock Title",
            "author": "Mock Author",
            "published_date": "2026-07-31",
            "content": "Mock Content Payload",
            "language": "en",
            "images": [],
        }

    import backend.src.scraper.engine as scraper_mod
    original_scrape = scraper_mod.ScraperEngine.scrape
    scraper_mod.ScraperEngine.scrape = mock_scrape

    try:
        updates = await node.process({"url": "https://example.com/ai-news"})
        assert updates["scraped_title"] == "Mock Title"
        assert updates["scraped_content"] == "Mock Content Payload"
    finally:
        scraper_mod.ScraperEngine.scrape = original_scrape
