"""Safe JSON extraction and Pydantic validation for LLM responses."""

from __future__ import annotations

import json
import re
from typing import Any, Dict, Type, TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


class ResponseParseError(ValueError):
    """Raised when an LLM response cannot be parsed or validated."""


def extract_json_payload(raw_text: str) -> Dict[str, Any]:
    """Extract and parse a JSON object from raw LLM output."""
    if not raw_text or not raw_text.strip():
        raise ResponseParseError("LLM returned an empty response.")

    cleaned = raw_text.strip()

    # Strip markdown code fences if present
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, flags=re.IGNORECASE)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            raise ResponseParseError("Expected a JSON object from the LLM response.")
        return parsed
    except json.JSONDecodeError:
        # Fallback: locate outermost {...}
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            try:
                parsed = json.loads(cleaned[start : end + 1])
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError as exc:
                raise ResponseParseError(
                    "LLM response did not contain valid JSON."
                ) from exc
        raise ResponseParseError("Could not find a valid JSON object in the LLM response.")


def parse_json_response(raw_text: str, schema: Type[T]) -> T:
    """Parse raw LLM text into a validated Pydantic model instance."""
    payload = extract_json_payload(raw_text)
    try:
        return schema.model_validate(payload)
    except ValidationError as exc:
        raise ResponseParseError(
            f"LLM response failed schema validation for {schema.__name__}: {exc.errors()[:3]}"
        ) from exc
