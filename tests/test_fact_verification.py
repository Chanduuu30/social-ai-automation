"""
Unit Test Suite for Module 12: Fact Verification Engine.

Tests multi-source cross-referencing, HIGH/MEDIUM/LOW confidence levels,
rejection of unsupported statements, database audit storage, and FactVerificationNode execution.
"""

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from backend.src.fact_verification.verifier import FactVerificationEngine
from backend.src.models.base import Base
from backend.src.models.fact_verification import ConfidenceLevel, VerificationStatus
from backend.src.schemas.fact_verification import FactVerificationRequest
from backend.src.schemas.knowledge import ArticleInput
from backend.src.services.fact_verification_service import FactVerificationService
from backend.src.workflow.nodes import FactVerificationNode


@pytest_asyncio.fixture
async def async_session():
    """Provides an isolated in-memory Async SQLite session for fact verification testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session

    await engine.dispose()


def test_fact_verification_confidence_and_rejection() -> None:
    """Verifies statements are classified as HIGH, MEDIUM, or REJECTED (LOW)."""
    verifier = FactVerificationEngine()

    references = [
        ArticleInput(
            url="https://gov.in/policy",
            title="Official Policy",
            content="India target for renewable energy is 500 GW by 2030.",
            trust_score=0.90,
        ),
        ArticleInput(
            url="https://reputable-news.org/energy",
            title="Energy Report",
            content="India target for renewable energy is 500 GW by 2030 according to ministry.",
            trust_score=0.85,
        ),
    ]

    # Statement 1: Corroborated by 2 sources -> HIGH
    stmt1 = "India target for renewable energy is 500 GW by 2030."
    res1 = verifier.verify_statement(stmt1, references)
    assert res1.status == VerificationStatus.VERIFIED
    assert res1.confidence_level == ConfidenceLevel.HIGH

    # Statement 2: Unsupported statement -> REJECTED (LOW)
    stmt2 = "Mars has a population of 5 million human residents."
    res2 = verifier.verify_statement(stmt2, references)
    assert res2.status == VerificationStatus.REJECTED
    assert res2.confidence_level == ConfidenceLevel.LOW
    assert res2.rejection_reason is not None


@pytest.mark.asyncio
async def test_fact_verification_service_persistence(async_session: AsyncSession) -> None:
    """Verifies FactVerificationService executes batch verification and persists records."""
    service = FactVerificationService(async_session)

    req = FactVerificationRequest(
        statements=[
            "Global AI market grows rapidly in 2026.",
            "Fake claim unsupported statement.",
        ],
        reference_articles=[
            ArticleInput(
                url="https://tech-journal.com/ai",
                title="AI Growth",
                content="Global AI market grows rapidly in 2026 with soaring enterprise adoption.",
                trust_score=0.90,
            )
        ],
    )

    batch_res = await service.verify_and_save(req)
    assert batch_res.total_submitted == 2
    assert batch_res.total_verified == 1
    assert batch_res.total_rejected == 1

    records = await service.list_records()
    assert len(records) == 2


@pytest.mark.asyncio
async def test_fact_verification_workflow_node() -> None:
    """Verifies FactVerificationNode processes statements and partitions verified vs rejected facts."""
    node = FactVerificationNode(
        node_id="verify_1",
        name="Verify Facts",
        parameters={
            "statements": ["Solar panels generate clean electricity."],
            "reference_articles": [
                {
                    "url": "https://energy.org",
                    "title": "Solar Energy",
                    "content": "Solar panels generate clean electricity for thousands of homes.",
                    "trust_score": 0.85,
                }
            ],
        },
    )

    updates = await node.process({})
    assert updates["verified_count"] == 1
    assert updates["rejected_count"] == 0
    assert len(updates["verified_facts"]) == 1
