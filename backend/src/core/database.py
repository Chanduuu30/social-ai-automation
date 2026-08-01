"""
Async Database Session & Connection Management Engine.

Provides SQLAlchemy 2.0 async engine creation, session factory initialization,
and FastAPI dependency injection session generators.
"""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from backend.src.config.settings import get_settings
from backend.src.core.logging import logger

# Active Engine Instance
_engine: AsyncEngine | None = None

# Active Session Maker
_async_session_factory: async_sessionmaker[AsyncSession] | None = None


def get_engine() -> AsyncEngine:
    """Retrieves or initializes the global SQLAlchemy AsyncEngine."""
    global _engine
    if _engine is None:
        settings = get_settings()
        database_url = settings.db.DATABASE_URL
        _engine = create_async_engine(
            database_url,
            echo=settings.db.DB_ECHO,
            pool_size=settings.db.DB_POOL_SIZE,
            max_overflow=settings.db.DB_MAX_OVERFLOW,
            pool_pre_ping=True,
            future=True,
        )
        logger.info(f"Database AsyncEngine created for URL pool size={settings.db.DB_POOL_SIZE}")
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Retrieves or initializes the async session factory."""
    global _async_session_factory
    if _async_session_factory is None:
        engine = get_engine()
        _async_session_factory = async_sessionmaker(
            bind=engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
            autocommit=False,
        )
    return _async_session_factory


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI async session dependency yielding transactional database sessions."""
    session_factory = get_session_factory()
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception as exc:
            await session.rollback()
            logger.error(f"Database session rollback triggered due to exception: {exc}")
            raise
        finally:
            await session.close()


async def close_db_engine() -> None:
    """Gracefully disposes of the global database engine connection pool."""
    global _engine, _async_session_factory
    if _engine is not None:
        await _engine.dispose()
        _engine = None
        _async_session_factory = None
        logger.info("Database connection engine disposed cleanly.")
