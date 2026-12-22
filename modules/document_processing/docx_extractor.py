"""DOCX text extraction using python-docx."""

from __future__ import annotations

import io
from typing import List

from docx import Document

from utils.logger import get_logger

logger = get_logger(__name__)


class DOCXExtractionError(RuntimeError):
    """Raised when text cannot be extracted from a DOCX file."""


def extract_text_from_docx(file_bytes: bytes, filename: str = "document.docx") -> str:
    """Extract paragraphs and table contents from DOCX bytes in memory.

    Args:
        file_bytes: Raw DOCX file content.
        filename: Original filename for logging and error context.

    Returns:
        Extracted plain text.

    Raises:
        DOCXExtractionError: If the DOCX is corrupted or unreadable.
    """
    try:
        doc = Document(io.BytesIO(file_bytes))
        parts: List[str] = []

        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if text:
                parts.append(text)

        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    parts.append(row_text)

        logger.info("Extracted DOCX '%s' (%d blocks).", filename, len(parts))
        return "\n".join(parts)
    except Exception as exc:
        logger.error("DOCX extraction failed for '%s': %s", filename, type(exc).__name__)
        raise DOCXExtractionError(
            f"Could not extract text from DOCX '{filename}'. "
            "The file may be corrupted or not a valid .docx document."
        ) from exc
