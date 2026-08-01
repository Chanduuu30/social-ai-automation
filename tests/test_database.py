"""
Unit Test Suite for Module 3: Database Layer.

Tests ORM Base model inheritance, mixins, tablename generation,
and BaseRepository generic CRUD operations using an in-memory Async SQLite session.
"""

import pytest
import pytest_asyncio
from sqlalchemy import String
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import Mapped, mapped_column

from backend.src.models.base import Base
from backend.src.models.mixins import UUIDMixin, TimestampMixin, SoftDeleteMixin
from backend.src.repositories.base import BaseRepository


class SampleArticle(Base, UUIDMixin, TimestampMixin, SoftDeleteMixin):
    """Sample domain model for testing repository & ORM functionality."""

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(String(1000), nullable=False)


@pytest_asyncio.fixture
async def async_session():
    """Provides an isolated in-memory SQLite AsyncSession for testing."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
    async with session_factory() as session:
        yield session

    await engine.dispose()


def test_tablename_snake_case_generation() -> None:
    """Verifies declarative base generates snake_case tablenames automatically."""
    assert SampleArticle.__tablename__ == "sample_article"


@pytest.mark.asyncio
async def test_repository_crud_operations(async_session: AsyncSession) -> None:
    """Verifies BaseRepository create, get, count, soft_delete, and delete operations."""
    repo = BaseRepository(SampleArticle, async_session)

    # 1. Test Create
    article = SampleArticle(title="AI Research Trends", content="Deep dive into FOSS LLMs")
    created = await repo.create(article)
    assert created.id is not None
    assert created.title == "AI Research Trends"
    assert created.is_deleted is False

    # 2. Test Get By ID
    retrieved = await repo.get_by_id(created.id)
    assert retrieved is not None
    assert retrieved.id == created.id

    # 3. Test Count
    count = await repo.count()
    assert count == 1

    # 4. Test Soft Delete
    soft_deleted = await repo.soft_delete(created.id)
    assert soft_deleted is True

    # Verify count excludes soft deleted items by default
    active_count = await repo.count(include_deleted=False)
    assert active_count == 0

    all_count = await repo.count(include_deleted=True)
    assert all_count == 1

    # 5. Test Hard Delete
    deleted = await repo.delete(created.id)
    assert deleted is True
    assert await repo.get_by_id(created.id) is None
