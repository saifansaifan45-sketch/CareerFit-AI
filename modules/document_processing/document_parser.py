"""Unified document parser supporting PDF, DOCX, and TXT files in memory."""

from __future__ import annotations

from dataclasses import dataclass

from modules.document_processing.docx_extractor import extract_text_from_docx
from modules.document_processing.pdf_extractor import extract_text_from_pdf
from modules.document_processing.text_cleaner import clean_text
from utils.logger import get_logger
from utils.validators import (
    DocumentValidationError,
    validate_extracted_text,
    validate_file_extension,
    validate_file_size,
)

logger = get_logger(__name__)


@dataclass(frozen=True)
class ParsedDocument:
    """Container for validated and cleaned document text."""

    filename: str
    extension: str
    text: str
    word_count: int
    char_count: int


class DocumentParser:
    """Parses uploaded resume or job description files without storing them on disk."""

    @staticmethod
    def _decode_txt(file_bytes: bytes, filename: str) -> str:
        """Decode TXT bytes trying UTF-8 first, then latin-1 fallback."""
        try:
            return file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                return file_bytes.decode("utf-8-sig")
            except UnicodeDecodeError:
                logger.warning("Falling back to latin-1 decoding for '%s'.", filename)
                return file_bytes.decode("latin-1", errors="replace")

    def parse(self, file_bytes: bytes, filename: str) -> ParsedDocument:
        """Validate, extract, clean, and verify a document from raw bytes.

        Args:
            file_bytes: Raw uploaded file bytes.
            filename: Original uploaded filename.

        Returns:
            ParsedDocument with cleaned text and metadata.

        Raises:
            DocumentValidationError: On invalid extension, size, or insufficient text.
        """
        ext = validate_file_extension(filename)
        validate_file_size(file_bytes, filename)

        if ext == ".pdf":
            raw_text = extract_text_from_pdf(file_bytes, filename)
        elif ext == ".docx":
            raw_text = extract_text_from_docx(file_bytes, filename)
        elif ext == ".txt":
            raw_text = self._decode_txt(file_bytes, filename)
        else:
            raise DocumentValidationError(f"Unsupported extension: {ext}")

        cleaned = clean_text(raw_text)
        validate_extracted_text(cleaned, filename)

        word_count = len(cleaned.split())
        logger.info("Successfully parsed '%s' (%d words).", filename, word_count)

        return ParsedDocument(
            filename=filename,
            extension=ext,
            text=cleaned,
            word_count=word_count,
            char_count=len(cleaned),
        )
