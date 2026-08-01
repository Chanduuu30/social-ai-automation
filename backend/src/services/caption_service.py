"""
Caption Generation Business Logic Service Layer.
"""

from backend.src.caption.generator import CaptionGeneratorEngine
from backend.src.schemas.caption import (
    CaptionGenerationRequest,
    MultiPlatformCaptionRequest,
    MultiPlatformCaptionResponse,
    SingleCaptionResponse,
)


class CaptionService:
    """Service managing social caption generation logic."""

    def __init__(self, engine: CaptionGeneratorEngine | None = None) -> None:
        self.engine = engine or CaptionGeneratorEngine()

    async def generate_single(self, req: CaptionGenerationRequest) -> SingleCaptionResponse:
        """Generates single platform caption."""
        return await self.engine.generate_caption(req)

    async def generate_multi(self, req: MultiPlatformCaptionRequest) -> MultiPlatformCaptionResponse:
        """Generates captions across all 4 platforms."""
        return await self.engine.generate_multi_platform(req)
