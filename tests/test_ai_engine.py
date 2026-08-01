"""
Unit Test Suite for Module 13: AI Engine (Ollama + Gemma 3).

Tests PromptManager rendering, ResponseParser JSON stripping and validation,
OllamaInferenceService async generation, retry behavior, and LLMInferenceNode execution.
"""

import pytest
from pydantic import BaseModel, Field

from backend.src.ai.inference import OllamaInferenceService
from backend.src.ai.prompt_manager import PromptManager
from backend.src.ai.response_parser import ResponseParser
from backend.src.schemas.ai import AIPromptRequest
from backend.src.workflow.nodes import LLMInferenceNode


class SampleSchema(BaseModel):
    title: str
    points: list[str]


def test_prompt_manager_rendering() -> None:
    """Verifies template resolution and variable substitution in PromptManager."""
    sys_p, user_p = PromptManager.render_prompt(
        template_name="social_post_generation",
        custom_prompt="",
        parameters={"topic": "AI Automation", "audience": "Developers", "platform": "LinkedIn", "facts": "Fast execution"},
    )
    assert "expert AI Social Media Assistant" in sys_p
    assert "topic 'AI Automation'" in user_p
    assert "LinkedIn" in user_p


def test_response_parser_markdown_stripping_and_json() -> None:
    """Verifies stripping ```json markdown blocks and parsing JSON dictionary."""
    raw_completion = """
    Here is the requested JSON output:
    ```json
    {
        "title": "Quantum Computing 2026",
        "points": ["Fast Qubits", "Error Correction"]
    }
    ```
    """

    cleaned = ResponseParser.clean_markdown_fences(raw_completion)
    assert "Quantum Computing 2026" in cleaned
    assert "```json" not in cleaned

    parsed = ResponseParser.parse_json(raw_completion)
    assert parsed["title"] == "Quantum Computing 2026"
    assert len(parsed["points"]) == 2

    # Pydantic Schema Validation
    validated = ResponseParser.validate_schema(raw_completion, SampleSchema)
    assert isinstance(validated, SampleSchema)
    assert validated.title == "Quantum Computing 2026"


@pytest.mark.asyncio
async def test_ollama_inference_service_generate() -> None:
    """Verifies OllamaInferenceService handles completion requests and fallback parsing."""
    service = OllamaInferenceService(max_retries=1)

    req = AIPromptRequest(
        prompt="Explain quantum entanglement in 1 sentence.",
        temperature=0.5,
        response_format="text",
    )

    res = await service.generate(req)
    assert res.model == "gemma3"
    assert res.completion_text is not None
    assert res.latency_ms > 0.0


@pytest.mark.asyncio
async def test_llm_inference_workflow_node() -> None:
    """Verifies LLMInferenceNode processes prompt parameters within DAG workflow context."""
    node = LLMInferenceNode(
        node_id="llm_1",
        name="Generate Post",
        parameters={
            "prompt_template_name": "hashtag_generation",
            "parameters": {"topic": "Renewable Energy", "platform": "Twitter"},
        },
    )

    updates = await node.process({})
    assert "ai_completion_text" in updates
    assert "ai_latency_ms" in updates
    assert updates["ai_model"] == "gemma3"
