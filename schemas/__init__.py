"""Pydantic data schemas for CareerFit AI."""

from schemas.analysis_schema import (
    AnalysisReport,
    CategoryScore,
    DifficultyAssessment,
    EligibilityAssessment,
    MatchingEvidence,
    PreparationEstimate,
    SkillMatchDetail,
    WeeklyPlanItem,
)
from schemas.job_schema import JobAnalysis
from schemas.resume_schema import EducationEntry, ExperienceEntry, ProjectEntry, ResumeAnalysis

__all__ = [
    "EducationEntry",
    "ExperienceEntry",
    "ProjectEntry",
    "ResumeAnalysis",
    "JobAnalysis",
    "SkillMatchDetail",
    "MatchingEvidence",
    "CategoryScore",
    "EligibilityAssessment",
    "DifficultyAssessment",
    "WeeklyPlanItem",
    "PreparationEstimate",
    "AnalysisReport",
]
