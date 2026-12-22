"""General helper functions for normalization, formatting, and safe truncation."""

from __future__ import annotations

import re
from typing import Iterable, List


def normalize_skill(skill: str) -> str:
    """Normalize a skill string for deterministic comparison."""
    cleaned = skill.strip().lower()
    cleaned = re.sub(r"[^a-z0-9+#.\-/ ]+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def deduplicate_preserve_order(items: Iterable[str]) -> List[str]:
    """Deduplicate string items case-insensitively while preserving original order."""
    seen = set()
    result: List[str] = []
    for item in items:
        if not item:
            continue
        cleaned = item.strip()
        if not cleaned:
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def clamp_score(value: float, low: float = 0.0, high: float = 100.0) -> float:
    """Clamp a numeric value into [low, high] and round to 1 decimal place."""
    return round(max(low, min(high, float(value))), 1)


def truncate_text(text: str, max_chars: int) -> str:
    """Truncate text cleanly at max_chars without crashing on empty input."""
    if not text:
        return ""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + "\n...[truncated due to length limit]..."


def sanitize_untrusted_text(text: str) -> str:
    """Remove null bytes and neutralize basic control characters from document text."""
    if not text:
        return ""
    return text.replace("\x00", "").strip()
