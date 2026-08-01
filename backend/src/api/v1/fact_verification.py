"""
Fact Verification Engine REST API Controllers.
"""

from typing import Sequence
import uuid
from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_async_session
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.models.fact_verification import FactVerificationRecord
from backend.src.schemas.fact_verification import (
    BatchFactVerificationResponse,
    FactVerificationRecordResponse,
    FactVerificationRequest,
)
from backend.src.services.fact_verification_service import FactVerificationService

router = APIRouter(prefix="/fact-verification", tags=["Fact Verification Engine"])


@router.post(
    "/verify",
    response_model=BatchFactVerificationResponse,
    status_code=status.HTTP_200_OK,
    summary="Cross-reference and verify candidate fact statements",
)
async def verify_facts(
    req: FactVerificationRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> BatchFactVerificationResponse:
    """Verifies statements against trusted reference sources, rates confidence (HIGH, MEDIUM, LOW), and rejects unsupported facts."""
    service = FactVerificationService(session)
    return await service.verify_and_save(req)


@router.get(
    "/records",
    response_model=list[FactVerificationRecordResponse],
    summary="List fact verification audit records",
)
async def list_verification_records(
    skip: int = 0,
    limit: int = 100,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(get_current_active_user),
) -> Sequence[FactVerificationRecord]:
    """Lists saved fact verification audit records."""
    service = FactVerificationService(session)
    return await service.list_records(skip=skip, limit=limit)
