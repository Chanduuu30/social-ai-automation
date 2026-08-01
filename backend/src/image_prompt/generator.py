"""
AI Image Prompt Generation Engine for Midjourney / Stable Diffusion / DALL-E.

Generates professional quality image prompts for Posters, Carousels, Instagram,
Facebook, and Awareness Campaigns using Gemma 3.
"""

from typing import Any
from backend.src.ai.inference import OllamaInferenceService
from backend.src.core.logging import logger
from backend.src.schemas.ai import AIPromptRequest
from backend.src.schemas.image_prompt import (
    CarouselPromptRequest,
    CarouselPromptResponse,
    ImageFormat,
    ImagePromptRequest,
    ImageStyle,
    SinglePromptResponse,
)


class ImagePromptGeneratorEngine:
    """Production AI Image Prompt Generator Engine."""

    DEFAULT_NEGATIVE_PROMPT = (
        "blurry, low quality, distorted text, watermarks, signature, disfigured, "
        "oversaturated, ugly, cropped, low resolution, grain, noise"
    )

    ASPECT_RATIOS: dict[ImageFormat, str] = {
        ImageFormat.POSTER: "--ar 4:5",
        ImageFormat.INSTAGRAM: "--ar 4:5",
        ImageFormat.FACEBOOK: "--ar 16:9",
        ImageFormat.AWARENESS_CAMPAIGN: "--ar 16:9",
        ImageFormat.CAROUSEL: "--ar 1:1",
    }

    def __init__(self, ai_service: OllamaInferenceService | None = None) -> None:
        self.ai_service = ai_service or OllamaInferenceService()

    async def generate_prompt(self, req: ImagePromptRequest) -> SinglePromptResponse:
        """Generates a single professional AI image prompt."""
        ar_tag = req.aspect_ratio_override or self.ASPECT_RATIOS.get(req.format, "--ar 1:1")

        sys_prompt = (
            "You are an expert AI Prompt Engineer for Midjourney, Stable Diffusion, and DALL-E 3. "
            "Generate highly detailed, photorealistic, and visually stunning image prompts. "
            "Return JSON with keys: 'positive_prompt', 'negative_prompt', 'lighting_and_color', 'composition_notes'."
        )

        palette_str = ", ".join(req.color_palette) if req.color_palette else "Professional modern color palette"
        user_prompt = (
            f"Generate an AI image prompt for format: {req.format.value}, style: {req.style.value}.\n"
            f"Topic: {req.topic}\n"
            f"Color Accents: {palette_str}\n"
            f"Aspect Ratio Tag: {ar_tag}\n\n"
            f"Ensure the prompt incorporates rich lighting, camera angles, textures, and octane rendering details."
        )

        ai_req = AIPromptRequest(
            prompt=user_prompt,
            system_prompt=sys_prompt,
            temperature=0.7,
            response_format="json",
        )

        ai_res = await self.ai_service.generate(ai_req)
        parsed = ai_res.parsed_json or {}

        # Construct high-quality fallback prompt if partial JSON returned
        pos_prompt = parsed.get(
            "positive_prompt",
            f"A professional, high-impact visual representation of '{req.topic}', {req.style.value.lower()} style, "
            f"cinematic lighting, vibrant colors ({palette_str}), 8k resolution, octane render, photorealistic details {ar_tag}",
        )
        if ar_tag not in pos_prompt:
            pos_prompt = f"{pos_prompt} {ar_tag}"

        neg_prompt = parsed.get("negative_prompt", self.DEFAULT_NEGATIVE_PROMPT)
        lighting = parsed.get("lighting_and_color", f"Volumetric lighting, {palette_str}")
        composition = parsed.get("composition_notes", "Centered hero composition, high visual contrast, crisp focus.")

        return SinglePromptResponse(
            format=req.format,
            style=req.style,
            aspect_ratio=ar_tag,
            positive_prompt=pos_prompt,
            negative_prompt=neg_prompt,
            lighting_and_color=lighting,
            composition_notes=composition,
        )

    async def generate_carousel_prompts(self, req: CarouselPromptRequest) -> CarouselPromptResponse:
        """Generates a multi-slide visual sequence for carousel posts with theme consistency."""
        slides: list[SinglePromptResponse] = []

        for slide_num in range(1, req.slide_count + 1):
            slide_topic = f"{req.topic} (Slide {slide_num}/{req.slide_count} sequence)"
            single_req = ImagePromptRequest(
                topic=slide_topic,
                format=ImageFormat.CAROUSEL,
                style=req.style,
            )
            slides.append(await self.generate_prompt(single_req))

        return CarouselPromptResponse(
            topic=req.topic,
            total_slides=len(slides),
            slides=slides,
        )
