"""
Content Cleaner Service Layer.
"""

from backend.src.schemas.cleaner import CleanContentRequest, CleanedContentResponse
from backend.src.utils.cleaner import ContentCleanerEngine


class CleanerService:
    """Service orchestrating content cleaning operations."""

    def __init__(self) -> None:
        self.engine = ContentCleanerEngine()

    def clean_content(self, request: CleanContentRequest) -> CleanedContentResponse:
        """Cleans raw text/HTML input content."""
        return self.engine.clean(request)
