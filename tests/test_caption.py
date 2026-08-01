"""
Unit Test Suite for Module 14: Caption Generator.

Tests single platform generation, tone profiles (Professional, Educational, Government Awareness),
multi-platform concurrent generation, and CaptionNode workflow integration.
"""

import pytest

from backend.src.caption.generator import CaptionGeneratorEngine
from backend.src.schemas.caption import (
    CaptionGenerationRequest,
    CaptionStyle,
    MultiPlatformCaptionRequest,
    SocialPlatform,
)
from backend.src.workflow.nodes import CaptionNode


@pytest.mark.asyncio
async def test_single_caption_generation_platforms_and_styles() -> None:
    """Verifies generating captions for Instagram, Twitter, LinkedIn, and Facebook under different styles."""
    engine = CaptionGeneratorEngine()

    # 1. Instagram + Educational
    req_ig = CaptionGenerationRequest(
        topic="National Clean Energy Scheme",
        verified_facts=["Solar capacity reached 100 GW in 2026."],
        platform=SocialPlatform.INSTAGRAM,
        style=CaptionStyle.EDUCATIONAL,
    )
    res_ig = await engine.generate_caption(req_ig)
    assert res_ig.platform == SocialPlatform.INSTAGRAM
    assert res_ig.style == CaptionStyle.EDUCATIONAL
    assert len(res_ig.hashtags) > 0

    # 2. Twitter + Professional (Length Constraint Verification)
    req_tw = CaptionGenerationRequest(
        topic="AI Governance Policy 2026",
        verified_facts=["New ethical safety standards mandated."],
        platform=SocialPlatform.TWITTER,
        style=CaptionStyle.PROFESSIONAL,
    )
    res_tw = await engine.generate_caption(req_tw)
    assert res_tw.platform == SocialPlatform.TWITTER
    assert res_tw.character_count <= 280

    # 3. Facebook + Government Awareness
    req_fb = CaptionGenerationRequest(
        topic="Cyber Crime Helpline 1930",
        verified_facts=["Report financial fraud within 24 hours on 1930."],
        platform=SocialPlatform.FACEBOOK,
        style=CaptionStyle.GOVERNMENT_AWARENESS,
    )
    res_fb = await engine.generate_caption(req_fb)
    assert res_fb.platform == SocialPlatform.FACEBOOK
    assert res_fb.style == CaptionStyle.GOVERNMENT_AWARENESS


@pytest.mark.asyncio
async def test_multi_platform_caption_generation() -> None:
    """Verifies generating captions for all 4 social media platforms concurrently."""
    engine = CaptionGeneratorEngine()

    req = MultiPlatformCaptionRequest(
        topic="Digital Literacy Campaign",
        verified_facts=["Free courses available at official gov portal."],
        style=CaptionStyle.GOVERNMENT_AWARENESS,
    )

    res = await engine.generate_multi_platform(req)
    assert res.topic == "Digital Literacy Campaign"
    assert len(res.captions) == 4
    assert SocialPlatform.INSTAGRAM in res.captions
    assert SocialPlatform.FACEBOOK in res.captions
    assert SocialPlatform.LINKEDIN in res.captions
    assert SocialPlatform.TWITTER in res.captions


@pytest.mark.asyncio
async def test_caption_workflow_node() -> None:
    """Verifies CaptionNode executes multi-platform generation within DAG workflow context."""
    node = CaptionNode(
        node_id="caption_1",
        name="Generate Social Captions",
        parameters={
            "topic": "Public Health Advisory",
            "verified_facts": ["Hydrate during heatwaves."],
            "style": "GOVERNMENT_AWARENESS",
            "multi_platform": True,
        },
    )

    updates = await node.process({})
    assert "captions" in updates
    assert "INSTAGRAM" in updates["captions"]
    assert "TWITTER" in updates["captions"]
