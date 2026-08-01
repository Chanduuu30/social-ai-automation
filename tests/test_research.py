"""
Unit Test Suite for Module 7: Research Engine.

Tests URL normalization, trust score calculation, canonical deduplication,
multi-source collection, and workflow ResearchNode execution.
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.src.models.base import Base
from backend.src.models.research import SourceType
from backend.src.research.collector import RawSourceItem, ResearchCollector
from backend.src.schemas.research import ResearchRequest
from backend.src.services.research_service import ResearchService
from backend.src.workflow.nodes import ResearchNode


@pytest_asyncio.fixture
async def async_session():
    """Provides an isolated in-memory Async SQLite session for research testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session

    await engine.dispose()


def test_url_normalization() -> None:
    """Verifies ResearchCollector strips tracking params and normalizes canonical URLs."""
    collector = ResearchCollector()
    raw_url = "HTTPS://PIB.GOV.IN/PressReleasePage.aspx?PRID=190000/&utm_source=twitter&fbclid=12345"
    clean_url = collector.normalize_url(raw_url)

    assert "utm_source" not in clean_url
    assert "fbclid" not in clean_url
    assert clean_url.startswith("https://pib.gov.in")


def test_trust_scoring_algorithm() -> None:
    """Verifies trust score calculation across domain TLDs and categories."""
    collector = ResearchCollector()

    gov_score = collector.calculate_trust_score("https://isro.gov.in/news", SourceType.GOVERNMENT)
    assert gov_score >= 0.95

    edu_score = collector.calculate_trust_score("https://mit.edu/research", SourceType.OFFICIAL_ORG)
    assert edu_score >= 0.90

    wiki_score = collector.calculate_trust_score("https://en.wikipedia.org/wiki/AI", SourceType.WIKIPEDIA)
    assert wiki_score >= 0.80

    blog_score = collector.calculate_trust_score("http://myblog.com/post", SourceType.BLOG)
    assert blog_score <= 0.60


def test_source_deduplication() -> None:
    """Verifies duplicate sources with tracking parameters are deduplicated to unique URLs."""
    collector = ResearchCollector()
    sources = [
        RawSourceItem(
            url="https://example.org/article?utm_source=fb",
            title="Article 1",
            summary="S1",
            source_type=SourceType.OFFICIAL_ORG,
        ),
        RawSourceItem(
            url="https://example.org/article",
            title="Article 1 Duplicate",
            summary="S2",
            source_type=SourceType.OFFICIAL_ORG,
        ),
    ]

    deduped = collector.deduplicate_sources(sources)
    assert len(deduped) == 1
    assert deduped[0].url == "https://example.org/article"


@pytest.mark.asyncio
async def test_research_service_execution(async_session: AsyncSession) -> None:
    """Verifies ResearchService executes topic query, saves sources, and returns structured JSON response."""
    service = ResearchService(async_session)
    req = ResearchRequest(
        query="Artificial Intelligence",
        target_languages=["en", "te"],
    )

    result = await service.execute_research(req)
    assert result.id is not None
    assert result.query == "Artificial Intelligence"
    assert result.total_sources_found >= 0
    assert result.average_trust_score >= 0.0


@pytest.mark.asyncio
async def test_research_workflow_node() -> None:
    """Verifies ResearchNode integrates directly into Workflow Engine context updates."""
    node = ResearchNode(
        node_id="res_node",
        name="Research AI",
        parameters={"query": "Generative AI"},
    )
    updates = await node.process({})
    assert "research_query" in updates
    assert "research_sources" in updates
    assert updates["research_query"] == "Generative AI"
