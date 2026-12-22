"""Tests for PDF, DOCX, TXT extraction and document validation."""

from __future__ import annotations

import io

import fitz
import pytest
from docx import Document

from modules.document_processing.document_parser import DocumentParser
from utils.validators import DocumentValidationError

SAMPLE_TEXT = (
    "Jane Doe Software Engineer with experience in Python, FastAPI, PostgreSQL, Docker, "
    "and building scalable backend APIs for analytics platforms."
)


def _make_pdf_bytes(text: str) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    rect = fitz.Rect(72, 72, 540, 720)
    page.insert_textbox(rect, text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


def _make_docx_bytes(text: str) -> bytes:
    doc = Document()
    doc.add_paragraph(text)
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_txt_extraction() -> None:
    parser = DocumentParser()
    result = parser.parse(SAMPLE_TEXT.encode("utf-8"), "resume.txt")
    assert result.extension == ".txt"
    assert "Python" in result.text
    assert result.word_count >= 15


def test_pdf_extraction() -> None:
    parser = DocumentParser()
    result = parser.parse(_make_pdf_bytes(SAMPLE_TEXT), "resume.pdf")
    assert result.extension == ".pdf"
    assert "Jane Doe" in result.text


def test_docx_extraction() -> None:
    parser = DocumentParser()
    result = parser.parse(_make_docx_bytes(SAMPLE_TEXT), "job.docx")
    assert result.extension == ".docx"
    assert "FastAPI" in result.text


def test_invalid_extension_rejected() -> None:
    parser = DocumentParser()
    with pytest.raises(DocumentValidationError, match="Unsupported file format"):
        parser.parse(b"some content", "resume.exe")


def test_empty_document_rejected() -> None:
    parser = DocumentParser()
    with pytest.raises(DocumentValidationError, match="empty"):
        parser.parse(b"", "resume.txt")


def test_insufficient_text_rejected() -> None:
    parser = DocumentParser()
    with pytest.raises(DocumentValidationError, match="too little meaningful text"):
        parser.parse(b"Too short text", "resume.txt")
