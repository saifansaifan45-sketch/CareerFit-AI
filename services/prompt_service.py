"""Loads external prompt templates from the prompts/ directory."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from config.settings import get_settings


class PromptService:
    """Manages prompt templates stored outside Python source files."""

    def __init__(self, prompts_dir: Path | None = None) -> None:
        self.prompts_dir = prompts_dir or get_settings().prompts_dir

    @lru_cache(maxsize=16)
    def _read_template(self, filename: str) -> str:
        path = self.prompts_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Prompt template not found: {path}")
        return path.read_text(encoding="utf-8")

    def render(self, template_name: str, **kwargs: Any) -> str:
        """Load a prompt template and substitute placeholders safely.

        Uses literal replace instead of str.format() so JSON braces inside
        prompt templates or untrusted documents never cause KeyError/ValueError.
        """
        template = self._read_template(template_name)
        rendered = template
        for key, value in kwargs.items():
            rendered = rendered.replace("{" + key + "}", str(value))
        return rendered
