"""
Fact Verification Business Logic Service Layer.
"""

from typing import Sequence
import uuid
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.fact_verification.verifier import FactVerificationEngine
from backend.src.models.fact_verification import FactVerificationRecord
from backend.src.repositories.fact_verification import FactVerificationRepository
from backend.src.schemas.fact_verification import BatchFactVerificationResponse, FactVerificationRequest


class FactVerificationService:
    """Service managing fact verification requests, rejection tracking, and persistence."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = FactVerificationRepository(session)
        self.engine = FactVerificationEngine()

    async def verify_and_save(self, req: FactVerificationRequest) -> BatchFactVerificationResponse:
        """Cross-references candidate facts, filters out unsupported facts, and saves audit records."""
        batch_res = self.engine.verify_batch(req.statements, req.reference_articles)

        # Persist audit records for all statements
        all_results = batch_res.verified_facts + batch_res.rejected_facts
        for res in all_results:
            record = FactVerificationRecord(
                statement=res.statement,
                status=res.status,
                confidence_level=res.confidence_level,
                verification_score=res.verification_score,
                supporting_sources=[s.model_dump() for s in res.supporting_sources],
                rejection_reason=res.rejection_reason,
            )
            await self.repo.create(record)

        return batch_res

    async def list_records(self, skip: int = 0, limit: int = 100) -> Sequence[FactVerificationRecord]:
        """Lists saved fact verification audit records."""
        return await self.repo.get_multi(skip=skip, limit=limit)
