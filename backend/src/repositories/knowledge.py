"""
Knowledge Engine Database Repository Layer.
"""

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.knowledge import KnowledgeBase
from backend.src.repositories.base import BaseRepository


class KnowledgeBaseRepository(BaseRepository[KnowledgeBase]):
    """Repository managing KnowledgeBase entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(KnowledgeBase, session)
