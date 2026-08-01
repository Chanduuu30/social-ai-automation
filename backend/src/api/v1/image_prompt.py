"""
AI Image Prompt Generator REST API Controllers.
"""

from fastapi import APIRouter, Depends, status

from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.schemas.image_prompt import (
    CarouselPromptRequest,
    CarouselPromptResponse,
    ImagePromptRequest,
    SinglePromptResponse,
)
from backend.src.services.image_prompt_service import ImagePromptService

router = APIRouter(prefix="/image-prompt", tags=["AI Image Prompt Generator"])


@router.post(
    "/generate",
    response_model=SinglePromptResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate single AI image prompt (Poster, Instagram, Facebook, Awareness)",
)
async def generate_single_image_prompt(
    req: ImagePromptRequest,
    current_user: User = Depends(get_current_active_user),
) -> SinglePromptResponse:
    """Generates professional quality AI image prompt with composition, lighting, style, and aspect ratio tags."""
    service = ImagePromptService()
    return await service.generate_single_prompt(req)


@router.post(
    "/generate-carousel",
    response_model=CarouselPromptResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate multi-slide carousel visual prompts",
)
async def generate_carousel_image_prompts(
    req: CarouselPromptRequest,
    current_user: User = Depends(get_current_active_user),
) -> CarouselPromptResponse:
    """Generates theme-consistent multi-slide carousel visual prompts."""
    service = ImagePromptService()
    return await service.generate_carousel_prompts(req)
