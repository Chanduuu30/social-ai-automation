"""
Unit Test Suite for Module 17: AI Image Prompt Generator.

Tests prompt generation for Poster, Carousel, Instagram, Facebook, and Awareness Campaigns,
aspect ratio tag formatting, negative prompt inclusion, and ImagePromptNode workflow integration.
"""

import pytest

from backend.src.image_prompt.generator import ImagePromptGeneratorEngine
from backend.src.schemas.image_prompt import (
    CarouselPromptRequest,
    ImageFormat,
    ImagePromptRequest,
    ImageStyle,
)
from backend.src.workflow.nodes import ImagePromptNode


@pytest.mark.asyncio
async def test_single_image_prompt_formats_and_styles() -> None:
    """Verifies prompt generation across Poster, Instagram, Facebook, and Awareness formats."""
    engine = ImagePromptGeneratorEngine()

    # 1. Poster Format
    req_poster = ImagePromptRequest(
        topic="Renewable Energy Revolution 2026",
        format=ImageFormat.POSTER,
        style=ImageStyle.DIGITAL_ART_3D,
        color_palette=["Emerald Green", "Gold"],
    )
    res_poster = await engine.generate_prompt(req_poster)
    assert res_poster.format == ImageFormat.POSTER
    assert "--ar 4:5" in res_poster.aspect_ratio
    assert "--ar 4:5" in res_poster.positive_prompt
    assert len(res_poster.negative_prompt) > 0

    # 2. Facebook Format
    req_fb = ImagePromptRequest(
        topic="Digital Empowerment Initiative",
        format=ImageFormat.FACEBOOK,
        style=ImageStyle.PHOTOREALISTIC,
    )
    res_fb = await engine.generate_prompt(req_fb)
    assert res_fb.format == ImageFormat.FACEBOOK
    assert "--ar 16:9" in res_fb.aspect_ratio

    # 3. Awareness Campaign Format
    req_awareness = ImagePromptRequest(
        topic="Cyber Fraud Prevention Helpline 1930",
        format=ImageFormat.AWARENESS_CAMPAIGN,
        style=ImageStyle.EDITORIAL_INFOGRAPHIC,
    )
    res_awareness = await engine.generate_prompt(req_awareness)
    assert res_awareness.format == ImageFormat.AWARENESS_CAMPAIGN
    assert "--ar 16:9" in res_awareness.aspect_ratio


@pytest.mark.asyncio
async def test_carousel_image_prompt_generation() -> None:
    """Verifies multi-slide carousel visual prompt sequence generation."""
    engine = ImagePromptGeneratorEngine()

    req = CarouselPromptRequest(
        topic="5 Steps to AI Safety",
        slide_count=3,
        style=ImageStyle.DIGITAL_ART_3D,
    )

    res = await engine.generate_carousel_prompts(req)
    assert res.topic == "5 Steps to AI Safety"
    assert res.total_slides == 3
    assert len(res.slides) == 3
    for s in res.slides:
        assert s.format == ImageFormat.CAROUSEL
        assert "--ar 1:1" in s.aspect_ratio


@pytest.mark.asyncio
async def test_image_prompt_workflow_node() -> None:
    """Verifies ImagePromptNode executes prompt generation within DAG workflow context."""
    node = ImagePromptNode(
        node_id="img_1",
        name="Generate Poster Visual Prompt",
        parameters={
            "topic": "Clean City Campaign",
            "format": "POSTER",
            "style": "MINIMALIST_VECTOR",
            "color_palette": ["Teal", "White"],
        },
    )

    updates = await node.process({})
    assert "image_prompt" in updates
    assert updates["image_prompt"]["format"] == "POSTER"
    assert "--ar 4:5" in updates["image_prompt"]["aspect_ratio"]
