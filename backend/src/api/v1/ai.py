"""
AI Engine REST API Controllers.
"""

from fastapi import APIRouter, Depends, status

from backend.src.ai.inference import OllamaInferenceService
from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.schemas.ai import AIInferenceResponse, AIPromptRequest

router = APIRouter(prefix="/ai", tags=["AI Engine (Ollama / Gemma 3)"])


@router.post(
    "/generate",
    response_model=AIInferenceResponse,
    status_code=status.HTTP_200_OK,
    summary="Execute LLM inference via Ollama + Gemma 3",
)
async def generate_completion(
    req: AIPromptRequest,
    current_user: User = Depends(get_current_active_user),
) -> AIInferenceResponse:
    """Executes Gemma 3 model completion using PromptManager templates, retry logic, and JSON parsing."""
    service = OllamaInferenceService()
    return await service.generate(req)
