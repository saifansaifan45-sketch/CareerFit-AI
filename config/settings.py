"""Centralized application settings loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Tuple

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    """Immutable configuration object for CareerFit AI."""

    app_name: str = "CareerFit AI"
    app_tagline: str = "Know your chances. Prepare smarter. Apply confidently."
    base_dir: Path = BASE_DIR
    prompts_dir: Path = field(default_factory=lambda: BASE_DIR / "prompts")
    reports_dir: Path = field(default_factory=lambda: BASE_DIR / "reports")

    # Groq API configuration
    groq_api_key: str = field(default_factory=lambda: os.getenv("GROQ_API_KEY", "").strip())
    groq_model: str = field(
        default_factory=lambda: os.getenv("GROQ_MODEL", "openai/gpt-oss-120b").strip()
    )
    groq_timeout_seconds: int = field(
        default_factory=lambda: int(os.getenv("GROQ_TIMEOUT_SECONDS", "60"))
    )
    groq_max_retries: int = field(
        default_factory=lambda: int(os.getenv("GROQ_MAX_RETRIES", "2"))
    )

    # Document constraints
    allowed_extensions: Tuple[str, ...] = (".pdf", ".docx", ".txt")
    max_file_size_mb: int = field(
        default_factory=lambda: int(os.getenv("MAX_FILE_SIZE_MB", "10"))
    )
    min_document_words: int = field(
        default_factory=lambda: int(os.getenv("MIN_DOCUMENT_WORDS", "15"))
    )
    max_text_chars_for_llm: int = 24000

    # Deterministic scoring weights (must sum to 1.0)
    weight_technical: float = 0.35
    weight_experience: float = 0.20
    weight_projects: float = 0.20
    weight_education: float = 0.10
    weight_additional: float = 0.15

    # Logging
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO").upper())

    @property
    def max_file_size_bytes(self) -> int:
        """Maximum allowed upload size in bytes."""
        return self.max_file_size_mb * 1024 * 1024

    def is_groq_configured(self) -> bool:
        """Return True if a non-placeholder Groq API key is present."""
        return bool(
            self.groq_api_key
            and self.groq_api_key != "your_groq_api_key_here"
            and len(self.groq_api_key) > 10
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings instance."""
    return Settings()
