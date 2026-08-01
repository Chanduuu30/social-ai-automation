"""
Caption Generator REST API Controllers.
"""

from fastapi import APIRouter, Depends, status

from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.schemas.caption import (
    CaptionGenerationRequest,
    MultiPlatformCaptionRequest,
    MultiPlatformCaptionResponse,
    SingleCaptionResponse,
)
from backend.src.services.caption_service import CaptionService

router = APIRouter(prefix="/caption", tags=["Caption Generator"])


@router.post(
    "/generate",
    response_model=SingleCaptionResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate social media caption for a specific platform and style",
)
async def generate_single_caption(
    req: CaptionGenerationRequest,
    current_user: User = Depends(get_current_active_user),
) -> SingleCaptionResponse:
    """Generates a social caption tailored for Instagram, Facebook, LinkedIn, or Twitter."""
    service = CaptionService()
    return await service.generate_single(req)


@router.post(
    "/generate-multi",
    response_model=MultiPlatformCaptionResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate captions across Instagram, Facebook, LinkedIn, and Twitter simultaneously",
)
async def generate_multi_platform_captions(
    req: MultiPlatformCaptionRequest,
    current_user: User = Depends(get_current_active_user),
) -> MultiPlatformCaptionResponse:
    """Generates social captions tailored across all 4 social media platforms concurrently."""
    service = CaptionService()
    return await service.generate_multi(req)
