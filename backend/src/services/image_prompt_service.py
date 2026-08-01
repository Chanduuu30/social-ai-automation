"""
AI Image Prompt Generator Business Logic Service Layer.
"""

from backend.src.image_prompt.generator import ImagePromptGeneratorEngine
from backend.src.schemas.image_prompt import (
    CarouselPromptRequest,
    CarouselPromptResponse,
    ImagePromptRequest,
    SinglePromptResponse,
)


class ImagePromptService:
    """Service managing AI Image Prompt generation logic."""

    def __init__(self, engine: ImagePromptGeneratorEngine | None = None) -> None:
        self.engine = engine or ImagePromptGeneratorEngine()

    async def generate_single_prompt(self, req: ImagePromptRequest) -> SinglePromptResponse:
        """Generates single AI image prompt."""
        return await self.engine.generate_prompt(req)

    async def generate_carousel_prompts(self, req: CarouselPromptRequest) -> CarouselPromptResponse:
        """Generates multi-slide carousel image prompts."""
        return await self.engine.generate_carousel_prompts(req)
