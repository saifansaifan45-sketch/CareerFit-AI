"""Helpers for consolidating structured skills from a ResumeAnalysis."""

from __future__ import annotations

from typing import List

from schemas.resume_schema import ResumeAnalysis
from utils.helpers import deduplicate_preserve_order


def collect_all_resume_skills(resume: ResumeAnalysis) -> List[str]:
    """Combine all technical skills, languages, frameworks, tools, and project tech."""
    combined: List[str] = []
    combined.extend(resume.skills)
    combined.extend(resume.programming_languages)
    combined.extend(resume.frameworks)
    combined.extend(resume.tools)
    for project in resume.projects:
        combined.extend(project.technologies)
    for exp in resume.experience:
        combined.extend(exp.technologies)
    return deduplicate_preserve_order(combined)
