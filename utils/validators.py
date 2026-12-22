"""Input validation helpers for uploaded documents and extracted text."""

from __future__ import annotations

from pathlib import Path
from typing import Tuple

from config.settings import get_settings


class DocumentValidationError(ValueError):
    """Raised when an uploaded document fails validation."""


def validate_file_extension(filename: str) -> str:
    """Validate that the file extension is supported and return it lowercased.

    Args:
        filename: Name of the uploaded file.

    Returns:
        Normalized lowercase file extension (e.g., '.pdf').

    Raises:
        DocumentValidationError: If extension is missing or unsupported.
    """
    settings = get_settings()
    ext = Path(filename).suffix.lower()
    if not ext or ext not in settings.allowed_extensions:
        allowed = ", ".join(e.lstrip(".").upper() for e in settings.allowed_extensions)
        raise DocumentValidationError(
            f"Unsupported file format '{ext or 'unknown'}' for '{filename}'. "
            f"Supported formats: {allowed}."
        )
    return ext


def validate_file_size(file_bytes: bytes, filename: str = "document") -> None:
    """Validate that the uploaded file is non-empty and within size limits.

    Args:
        file_bytes: Raw bytes of the uploaded file.
        filename: Name used for error reporting.

    Raises:
        DocumentValidationError: If file is empty or exceeds max size.
    """
    settings = get_settings()
    size = len(file_bytes)
    if size == 0:
        raise DocumentValidationError(f"The uploaded file '{filename}' is empty.")
    if size > settings.max_file_size_bytes:
        mb = size / (1024 * 1024)
        raise DocumentValidationError(
            f"The file '{filename}' is {mb:.1f} MB, exceeding the "
            f"{settings.max_file_size_mb} MB limit."
        )


def validate_extracted_text(text: str, filename: str = "document") -> Tuple[bool, str]:
    """Validate that extracted document text contains sufficient meaningful content.

    Args:
        text: Cleaned extracted text.
        filename: Name used for error reporting.

    Returns:
        Tuple of (is_valid, message).
    """
    settings = get_settings()
    stripped = (text or "").strip()
    if not stripped:
        raise DocumentValidationError(
            f"No readable text could be extracted from '{filename}'. "
            "If this is a scanned PDF, please provide a text-based PDF, DOCX, or TXT file."
        )

    words = [w for w in stripped.split() if any(ch.isalnum() for ch in w)]
    if len(words) < settings.min_document_words:
        raise DocumentValidationError(
            f"'{filename}' contains too little meaningful text ({len(words)} words). "
            f"Please upload a complete document (at least {settings.min_document_words} words)."
        )

    return True, f"Validated {len(words)} words from '{filename}'."
