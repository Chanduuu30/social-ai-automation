"""
AI Model Completion Response Parser & JSON Validator.

Strips markdown fences, extracts JSON blocks, parses dictionaries,
and validates output against Pydantic schema targets.
"""

import json
import re
from typing import Any, Type
from pydantic import BaseModel, ValidationError

from backend.src.core.logging import logger


class ResponseParser:
    """Parser & Validator for LLM Outputs."""

    @classmethod
    def clean_markdown_fences(cls, raw_text: str) -> str:
        """Strips ```json ... ``` code blocks and surrounding whitespace."""
        text = raw_text.strip()
        # Regex match triple backtick block
        match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return text

    @classmethod
    def parse_json(cls, raw_text: str) -> dict[str, Any]:
        """Extracts and parses JSON dict from completion text.

        Args:
            raw_text: Raw LLM completion text string.

        Returns:
            dict[str, Any]: Parsed JSON dictionary.

        Raises:
            ValueError: If valid JSON object cannot be extracted.
        """
        cleaned = cls.clean_markdown_fences(raw_text)

        try:
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                return parsed
            elif isinstance(parsed, list):
                return {"items": parsed}
            else:
                return {"result": parsed}
        except json.JSONDecodeError:
            # Fallback regex extraction for inline {...}
            dict_match = re.search(r"(\{.*\})", cleaned, re.DOTALL)
            if dict_match:
                try:
                    return json.loads(dict_match.group(1))
                except json.JSONDecodeError:
                    pass

            logger.error(f"Failed to parse JSON from completion: {raw_text[:200]}")
            raise ValueError(f"Completion output is not valid JSON: {raw_text[:100]}...")

    @classmethod
    def validate_schema(cls, raw_text: str, schema_cls: Type[BaseModel]) -> BaseModel:
        """Parses and validates completion text against a target Pydantic model class."""
        json_data = cls.parse_json(raw_text)
        try:
            return schema_cls.model_validate(json_data)
        except ValidationError as err:
            logger.error(f"Pydantic schema validation error: {err}")
            raise ValueError(f"Response JSON failed schema validation: {err}") from err
