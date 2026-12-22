"""Tests for JobAnalyzer and JobAnalysis schema validation with mocked Groq."""

from __future__ import annotations

import json
from unittest.mock import MagicMock

from modules.job_analysis.job_analyzer import JobAnalyzer


def test_job_analyzer_classifies_and_deduplicates_skills() -> None:
    mock_groq = MagicMock()
    mock_groq.generate_json.return_value = json.dumps(
        {
            "company_name": "Acme Corp",
            "job_title": "Backend Intern",
            "job_category": "Software Engineering",
            "job_type": "Internship",
            "seniority_level": "Intern",
            "mandatory_skills": ["Python", "SQL"],
            "preferred_skills": ["sql", "Docker"],
            "optional_skills": ["Kubernetes", "Docker"],
            "education_required": ["Pursuing B.Sc. in CS"],
            "responsibilities": ["Build REST APIs"],
            "eligibility_criteria": ["Must be enrolled in a university"],
            "selection_process": ["Technical Interview"],
            "domain_knowledge": ["Web APIs"],
            "summary": "Backend engineering internship at Acme Corp.",
        }
    )
    analyzer = JobAnalyzer(mock_groq)
    result = analyzer.analyze("Acme Corp Backend Intern Python SQL Docker")
    assert result.job_type == "Internship"
    assert result.mandatory_skills == ["Python", "SQL"]
    assert result.preferred_skills == ["Docker"]
    assert result.optional_skills == ["Kubernetes"]
