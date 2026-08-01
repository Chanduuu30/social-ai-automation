"""
Translation Engine REST API Controllers.
"""

from fastapi import APIRouter, Depends, status

from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.schemas.translation import TranslationRequest, TranslationResponse
from backend.src.services.translation_service import TranslationService

router = APIRouter(prefix="/translation", tags=["Translation Engine (English -> Telugu)"])


@router.post(
    "/translate",
    response_model=TranslationResponse,
    status_code=status.HTTP_200_OK,
    summary="Translate text from English to Telugu preserving formatting & hashtags",
)
async def translate_text(
    req: TranslationRequest,
    current_user: User = Depends(get_current_active_user),
) -> TranslationResponse:
    """Executes English to Telugu text translation using Ollama Gemma 3 while protecting English hashtags."""
    service = TranslationService()
    return await service.translate_text(req)
