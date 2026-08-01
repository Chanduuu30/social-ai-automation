"""
Unit Test Suite for Module 11: Knowledge Engine.

Tests multi-article synthesis, fact extraction, statistics extraction, helpline extraction,
government guidelines extraction, database persistence, and KnowledgeNode execution.
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.src.knowledge.extractor import KnowledgeExtractorEngine
from backend.src.models.base import Base
from backend.src.schemas.knowledge import ArticleInput, KnowledgeMergeRequest
from backend.src.services.knowledge_service import KnowledgeService
from backend.src.workflow.nodes import KnowledgeNode


@pytest_asyncio.fixture
async def async_session():
    """Provides an isolated in-memory Async SQLite session for knowledge engine testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session

    await engine.dispose()


def test_knowledge_extraction_pipeline() -> None:
    """Verifies KnowledgeExtractorEngine extracts facts, stats, helplines, guidelines, and tips accurately."""
    extractor = KnowledgeExtractorEngine()

    articles = [
        ArticleInput(
            url="https://pib.gov.in/press1",
            title="Ministry Announcement",
            content="""
            The Ministry launched a new Digital AI Policy guideline.
            India recorded a 45% increase in renewable energy adoption.
            Emergency Helpline: Call 1800-111-2222 or email support@gov.in.
            Ensure you register on the portal before deadline.
            """,
            trust_score=0.95,
        ),
        ArticleInput(
            url="https://example.org/report",
            title="Tech Report",
            content="""
            Global AI adoption reached $50 billion in 2026.
            Always verify news sources before publishing content.
            """,
            trust_score=0.88,
        ),
    ]

    res = extractor.extract_knowledge("AI Policy & Energy", articles)

    assert len(res["references"]) == 2
    assert any("45%" in s["value"] for s in res["statistics"])
    assert any("1800-111-2222" in h["contact"] for h in res["helplines"])
    assert len(res["gov_guidelines"]) >= 1
    assert len(res["tips"]) >= 1
    assert len(res["facts"]) >= 1


@pytest.mark.asyncio
async def test_knowledge_service_persistence(async_session: AsyncSession) -> None:
    """Verifies KnowledgeService extracts knowledge, saves KnowledgeBase entity, and returns response."""
    service = KnowledgeService(async_session)

    req = KnowledgeMergeRequest(
        topic_query="Renewable Energy",
        articles=[
            ArticleInput(
                url="https://isro.gov.in/energy",
                title="ISRO Solar Mission",
                content="ISRO launched a new solar satellite scheme with 99% accuracy.",
                trust_score=0.98,
            )
        ],
    )

    kb = await service.extract_and_save(req)
    assert kb.id is not None
    assert kb.topic_query == "Renewable Energy"
    assert kb.total_sources_merged == 1
    assert len(kb.statistics) >= 1


@pytest.mark.asyncio
async def test_knowledge_workflow_node() -> None:
    """Verifies KnowledgeNode process method integrates into Workflow Engine context updates."""
    node = KnowledgeNode(
        node_id="know_1",
        name="Extract Knowledge",
        parameters={"topic_query": "AI Research"},
    )

    ctx = {
        "articles": [
            {
                "url": "https://example.com/ai",
                "title": "AI Paper",
                "content": "Ensure you test models with 100% accuracy.",
                "trust_score": 0.9,
            }
        ]
    }

    updates = await node.process(ctx)
    assert "knowledge_base" in updates
    assert updates["extracted_stats_count"] >= 1
