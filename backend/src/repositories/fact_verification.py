"""
Fact Verification Database Repository Layer.
"""

import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.fact_verification import FactVerificationRecord
from backend.src.repositories.base import BaseRepository


class FactVerificationRepository(BaseRepository[FactVerificationRecord]):
    """Repository managing FactVerificationRecord entities."""

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(FactVerificationRecord, session)
