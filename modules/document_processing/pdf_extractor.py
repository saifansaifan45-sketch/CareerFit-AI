"""PDF text extraction using PyMuPDF (fitz)."""

from __future__ import annotations

import fitz

from utils.logger import get_logger

logger = get_logger(__name__)


class PDFExtractionError(RuntimeError):
    """Raised when text cannot be extracted from a PDF file."""


def extract_text_from_pdf(file_bytes: bytes, filename: str = "document.pdf") -> str:
    """Extract text from PDF bytes in memory without saving to disk.

    Args:
        file_bytes: Raw PDF file content.
        filename: Original filename for logging and error context.

    Returns:
        Extracted plain text across all pages.

    Raises:
        PDFExtractionError: If the PDF is corrupted, encrypted, or unreadable.
    """
    try:
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            if doc.is_encrypted:
                raise PDFExtractionError(
                    f"'{filename}' is password-protected and cannot be read. "
                    "Please upload an unlocked PDF."
                )
            pages = [page.get_text("text") for page in doc]
            logger.info("Extracted PDF '%s' (%d pages).", filename, len(pages))
            return "\n".join(pages)
    except PDFExtractionError:
        raise
    except Exception as exc:
        logger.error("PDF extraction failed for '%s': %s", filename, type(exc).__name__)
        raise PDFExtractionError(
            f"Could not extract text from PDF '{filename}'. "
            "The file may be corrupted or in an unsupported format."
        ) from exc
