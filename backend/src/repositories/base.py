"""
Abstract Base Repository Pattern Implementation.

Provides generic async CRUD data access operations for SQLAlchemy 2.0 ORM models.
"""

from typing import Generic, Sequence, Type, TypeVar
import uuid
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):
    """Generic async repository interface handling standard CRUD operations."""

    def __init__(self, model: Type[ModelType], session: AsyncSession) -> None:
        """Initializes the repository with a specific ORM model and async session.

        Args:
            model: SQLAlchemy ORM model class.
            session: Active AsyncSession transaction.
        """
        self.model = model
        self.session = session

    async def get_by_id(self, entity_id: uuid.UUID) -> ModelType | None:
        """Retrieves a single record by its UUID primary key."""
        stmt = select(self.model).where(self.model.id == entity_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False,
    ) -> Sequence[ModelType]:
        """Retrieves multiple records with offset pagination."""
        stmt = select(self.model)
        if not include_deleted and hasattr(self.model, "is_deleted"):
            stmt = stmt.where(self.model.is_deleted == False)  # noqa: E712
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def create(self, instance: ModelType) -> ModelType:
        """Persists a new model instance into the database."""
        self.session.add(instance)
        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def update(self, instance: ModelType) -> ModelType:
        """Flushes and updates an existing model instance."""
        await self.session.flush()
        await self.session.refresh(instance)
        return instance

    async def delete(self, entity_id: uuid.UUID) -> bool:
        """Hard deletes a record by its UUID primary key."""
        entity = await self.get_by_id(entity_id)
        if entity is None:
            return False
        await self.session.delete(entity)
        await self.session.flush()
        return True

    async def soft_delete(self, entity_id: uuid.UUID) -> bool:
        """Soft deletes a record if the model supports SoftDeleteMixin."""
        entity = await self.get_by_id(entity_id)
        if entity is None or not hasattr(entity, "soft_delete"):
            return False
        entity.soft_delete()
        await self.session.flush()
        return True

    async def count(self, include_deleted: bool = False) -> int:
        """Counts total records matching criteria."""
        stmt = select(func.count()).select_from(self.model)
        if not include_deleted and hasattr(self.model, "is_deleted"):
            stmt = stmt.where(self.model.is_deleted == False)  # noqa: E712
        result = await self.session.execute(stmt)
        return result.scalar_one() or 0
