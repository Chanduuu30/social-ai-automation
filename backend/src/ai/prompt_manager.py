"""
Prompt Template Manager for Gemma 3 / Ollama Inference.

Manages system instructions, prompt templates, parameter substitution,
and task-specific formatting rules.
"""

from typing import Any
from backend.src.core.logging import logger


class PromptManager:
    """Production Prompt Template Manager."""

    DEFAULT_SYSTEM_PROMPT = (
        "You are an expert AI Social Media Assistant and Content Strategist. "
        "Provide factual, clear, engaging, and accurate responses."
    )

    JSON_SYSTEM_PROMPT = (
        "You are a precise JSON generation API. "
        "Return ONLY a valid JSON object matching the requested fields. "
        "Do NOT include markdown formatting, preambles, or explanations outside the JSON."
    )

    TEMPLATES: dict[str, dict[str, str]] = {
        "social_post_generation": {
            "system": DEFAULT_SYSTEM_PROMPT,
            "prompt": "Create an engaging social media post about topic '{topic}' targeting '{audience}' platform '{platform}'. Verified Facts: {facts}",
        },
        "fact_summary": {
            "system": JSON_SYSTEM_PROMPT,
            "prompt": "Summarize the following verified facts into a structured bullet list:\n\n{facts}",
        },
        "translation": {
            "system": "You are a professional multilingual translator.",
            "prompt": "Translate the following text into target language '{target_language}':\n\n{text}",
        },
        "caption_generation": {
            "system": DEFAULT_SYSTEM_PROMPT,
            "prompt": "Generate 3 creative social media captions for this image/topic: '{topic}'. Tone: '{tone}'.",
        },
        "hashtag_generation": {
            "system": DEFAULT_SYSTEM_PROMPT,
            "prompt": "Generate 10 trending, high-conversion hashtags for topic: '{topic}' on '{platform}'.",
        },
    }

    @classmethod
    def render_prompt(
        cls,
        template_name: str,
        custom_prompt: str,
        parameters: dict[str, Any],
        system_override: str | None = None,
        is_json: bool = False,
    ) -> tuple[str, str]:
        """Renders system prompt and user prompt string with parameter substitution.

        Args:
            template_name: Name of registered template or 'custom'.
            custom_prompt: Raw user prompt string.
            parameters: Dictionary of variables for substitution.
            system_override: Optional system prompt string override.
            is_json: Whether JSON formatting system prompt is requested.

        Returns:
            tuple[str, str]: (rendered_system_prompt, rendered_user_prompt)
        """
        # Resolve template
        template = cls.TEMPLATES.get(template_name)
        if template:
            sys_p = template.get("system", cls.DEFAULT_SYSTEM_PROMPT)
            user_p = template.get("prompt", custom_prompt)
        else:
            sys_p = cls.DEFAULT_SYSTEM_PROMPT
            user_p = custom_prompt if custom_prompt else ""

        # Overrides
        if system_override:
            sys_p = system_override
        elif is_json:
            sys_p = cls.JSON_SYSTEM_PROMPT

        # Parameter Substitution
        try:
            rendered_user_p = user_p.format(**parameters) if parameters else user_p
        except KeyError as err:
            logger.warning(f"Prompt template key missing: {err}. Using raw string.")
            rendered_user_p = user_p

        return sys_p, rendered_user_p
