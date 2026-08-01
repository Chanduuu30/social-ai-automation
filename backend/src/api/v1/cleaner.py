"""
Content Cleaning Engine REST API Controllers.
"""

from fastapi import APIRouter, Depends, status

from backend.src.dependencies.auth import get_current_active_user
from backend.src.models.user import User
from backend.src.schemas.cleaner import CleanContentRequest, CleanedContentResponse
from backend.src.services.cleaner_service import CleanerService

router = APIRouter(prefix="/cleaner", tags=["Content Cleaning Engine"])


@router.post(
    "/clean",
    response_model=CleanedContentResponse,
    status_code=status.HTTP_200_OK,
    summary="Clean and sanitize raw HTML or text content",
)
async def clean_content(
    req: CleanContentRequest,
    current_user: User = Depends(get_current_active_user),
) -> CleanedContentResponse:
    """Strips HTML tags, CSS, JavaScript, headers, footers, ads, cookie popups, and duplicate paragraphs."""
    service = CleanerService()
    return service.clean_content(req)
