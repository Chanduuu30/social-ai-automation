"""
Translation Engine Business Logic Service Layer.
"""

from backend.src.schemas.translation import TranslationRequest, TranslationResponse
from backend.src.translation.engine import TranslationEngine


class TranslationService:
    """Service managing text translation jobs."""

    def __init__(self, engine: TranslationEngine | None = None) -> None:
        self.engine = engine or TranslationEngine()

    async def translate_text(self, req: TranslationRequest) -> TranslationResponse:
        """Executes text translation using Ollama Gemma 3."""
        return await self.engine.translate(req)
