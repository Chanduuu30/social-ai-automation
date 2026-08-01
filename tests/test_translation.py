"""
Unit Test Suite for Module 15: Translation Engine (English -> Telugu).

Tests hashtag protection/restoration, Ollama Gemma 3 translation execution,
formatting preservation, and TranslationNode workflow integration.
"""

import pytest

from backend.src.schemas.translation import TranslationRequest
from backend.src.translation.engine import TranslationEngine
from backend.src.workflow.nodes import TranslationNode


def test_hashtag_protection_and_restoration() -> None:
    """Verifies English hashtags are extracted into placeholders and restored untouched."""
    engine = TranslationEngine()

    original = "Clean energy scheme launch! #GovernmentScheme #SolarPower #India2026"
    protected, hashtags, placeholder_map = engine.protect_hashtags(original)

    assert "#GovernmentScheme" not in protected
    assert "__HT_0__" in protected
    assert len(hashtags) == 3
    assert hashtags == ["#GovernmentScheme", "#SolarPower", "#India2026"]

    # Test restoration
    mock_translated_protected = "పరిశుభ్రమైన ఇంధన పథకం ప్రారంభం! __HT_0__ __HT_1__ __HT_2__"
    restored = engine.restore_hashtags(mock_translated_protected, placeholder_map)

    assert "#GovernmentScheme" in restored
    assert "#SolarPower" in restored
    assert "#India2026" in restored
    assert "__HT_0__" not in restored


@pytest.mark.asyncio
async def test_english_to_telugu_translation() -> None:
    """Verifies English to Telugu translation request via Ollama Gemma 3."""
    engine = TranslationEngine()

    req = TranslationRequest(
        text="Important Update: Solar capacity increased by 50%. #SolarEnergy #TechNews",
        source_language="English",
        target_language="Telugu",
        preserve_hashtags=True,
    )

    res = await engine.translate(req)
    assert res.target_language == "Telugu"
    assert res.original_text == req.text
    assert "#SolarEnergy" in res.hashtags_preserved
    assert "#TechNews" in res.hashtags_preserved
    assert len(res.translated_text) > 0


@pytest.mark.asyncio
async def test_translation_workflow_node() -> None:
    """Verifies TranslationNode executes English to Telugu translation in workflow engine."""
    node = TranslationNode(
        node_id="trans_1",
        name="Translate to Telugu",
        parameters={
            "text": "Cyber safety tips for students. #CyberSafety #Education",
            "target_language": "Telugu",
        },
    )

    updates = await node.process({})
    assert "translated_text" in updates
    assert updates["target_language"] == "Telugu"
    assert "#CyberSafety" in updates["hashtags_preserved"]
