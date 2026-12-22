"""Tests for ResumeAnalyzer and ResumeAnalysis Pydantic validation with mocked Groq."""

from __future__ import annotations

import json
from unittest.mock import MagicMock

import pytest

from modules.resume_analysis.resume_analyzer import ResumeAnalyzer
from services.response_parser import ResponseParseError


def test_resume_analyzer_valid_json() -> None:
    mock_groq = MagicMock()
    mock_groq.generate_json.return_value = json.dumps(
        {
            "candidate_name": "Alex Rivera",
            "summary": "Backend engineer experienced with Python and SQL.",
            "total_experience_years": 2.0,
            "education": [{"degree": "B.Sc. Computer Science", "institution": "State University"}],
            "skills": ["Python", "SQL", "python"],
            "programming_languages": ["Python", "JavaScript"],
            "frameworks": ["FastAPI"],
            "tools": ["Docker", "Git"],
            "experience": [],
            "projects": [],
            "certifications": [],
            "achievements": [],
            "strongest_areas": ["Backend APIs"],
        }
    )
    analyzer = ResumeAnalyzer(mock_groq)
    result = analyzer.analyze("Alex Rivera Python SQL FastAPI Docker")
    assert result.candidate_name == "Alex Rivera"
    assert result.skills == ["Python", "SQL"]  # deduplicated case-insensitively
    mock_groq.generate_json.assert_called_once()


def test_resume_analyzer_invalid_json_raises() -> None:
    mock_groq = MagicMock()
    mock_groq.generate_json.return_value = "not valid json at all"
    analyzer = ResumeAnalyzer(mock_groq)
    with pytest.raises(ResponseParseError):
        analyzer.analyze("Alex Rivera Python SQL")
