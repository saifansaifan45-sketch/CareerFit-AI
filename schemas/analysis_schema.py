"""Pydantic schemas for matching evidence, scoring, difficulty, and final report."""

from __future__ import annotations

import json
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

from schemas.job_schema import JobAnalysis
from schemas.resume_schema import ResumeAnalysis


class SkillMatchDetail(BaseModel):
    """Evidence for a single required/preferred skill comparison."""

    skill: str
    classification: Literal["Mandatory", "Preferred", "Optional"] = "Mandatory"
    status: Literal["Matched", "Partial", "Missing", "Unknown"] = "Missing"
    evidence: str = Field(default="", description="Resume evidence or explanation.")
    transferable_from: Optional[str] = None

    @field_validator("classification", mode="before")
    @classmethod
    def normalize_classification(cls, v: object) -> str:
        if not isinstance(v, str):
            return "Optional"
        low = v.strip().lower()
        if low in ("mandatory", "required", "must-have", "must have", "essential", "core"):
            return "Mandatory"
        if low in ("preferred", "nice-to-have", "nice to have", "desired", "good to have", "bonus"):
            return "Preferred"
        if low in ("optional", "soft", "other", "general", "secondary"):
            return "Optional"
        return "Optional"


class MatchingEvidence(BaseModel):
    """LLM-extracted matching evidence fed into the deterministic Python scoring engine."""

    skill_matches: List[SkillMatchDetail] = Field(default_factory=list)
    experience_alignment_score: float = Field(default=0.0, ge=0.0, le=100.0)
    experience_rationale: str = Field(default="")
    project_relevance_score: float = Field(default=0.0, ge=0.0, le=100.0)
    project_rationale: str = Field(default="")
    education_alignment_score: float = Field(default=0.0, ge=0.0, le=100.0)
    education_rationale: str = Field(default="")
    additional_requirements_score: float = Field(default=0.0, ge=0.0, le=100.0)
    additional_rationale: str = Field(default="")
    missing_mandatory_qualifications: List[str] = Field(default_factory=list)
    unknown_information: List[str] = Field(default_factory=list)
    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    selection_stage_assessment: str = Field(default="")


class CategoryScore(BaseModel):
    """Score breakdown for one weighted matching category."""

    name: str
    weight: float = Field(..., ge=0.0, le=1.0)
    score: float = Field(..., ge=0.0, le=100.0)
    weighted_contribution: float = Field(..., ge=0.0, le=100.0)
    explanation: str = ""


class EligibilityAssessment(BaseModel):
    """Explicit separation between eligibility and skill match score."""

    status: Literal[
        "Eligible (Based on Available Data)",
        "Review Mandatory Requirements",
        "Potential Eligibility Concern",
        "Insufficient Information",
    ] = "Insufficient Information"
    missing_mandatory: List[str] = Field(default_factory=list)
    unknown_items: List[str] = Field(default_factory=list)
    notes: str = ""


class DifficultyAssessment(BaseModel):
    """Vacancy and interview difficulty ratings on a 1-10 scale."""

    overall_difficulty: float = Field(..., ge=1.0, le=10.0)
    technical_difficulty: float = Field(..., ge=1.0, le=10.0)
    experience_difficulty: float = Field(..., ge=1.0, le=10.0)
    interview_difficulty: float = Field(..., ge=1.0, le=10.0)
    difficulty_label: str = "Moderate"
    evidence_based_factors: List[str] = Field(default_factory=list)
    estimated_factors: List[str] = Field(default_factory=list)
    explanation: str = ""


class WeeklyPlanItem(BaseModel):
    """One week or phase in the preparation roadmap."""

    week: str
    focus_area: str
    topics: List[str] = Field(default_factory=list)
    practical_exercise: str = ""

    @model_validator(mode="before")
    @classmethod
    def parse_json_string(cls, v: object) -> object:
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                pass
        return v


class PreparationEstimate(BaseModel):
    """Estimated preparation timeline and study roadmap."""

    minimum_weeks: int = Field(..., ge=0)
    recommended_weeks: int = Field(..., ge=0)
    minimum_estimate_label: str = ""
    recommended_estimate_label: str = ""
    topics_to_prioritize: List[str] = Field(default_factory=list)
    practical_exercises: List[str] = Field(default_factory=list)
    suggested_projects: List[str] = Field(default_factory=list)
    weekly_study_plan: List[WeeklyPlanItem] = Field(default_factory=list)
    disclaimer: str = (
        "Preparation estimates are guidance based on identified gaps and existing skills. "
        "They do not guarantee selection."
    )


class AnalysisReport(BaseModel):
    """Complete CareerFit AI analysis report."""

    resume: ResumeAnalysis
    job: JobAnalysis

    overall_match_score: float = Field(..., ge=0.0, le=100.0)
    technical_score: float = Field(..., ge=0.0, le=100.0)
    experience_score: float = Field(..., ge=0.0, le=100.0)
    project_score: float = Field(..., ge=0.0, le=100.0)
    education_score: float = Field(..., ge=0.0, le=100.0)
    additional_score: float = Field(..., ge=0.0, le=100.0)

    category_scores: List[CategoryScore] = Field(default_factory=list)
    skill_matches: List[SkillMatchDetail] = Field(default_factory=list)
    matched_skills: List[str] = Field(default_factory=list)
    partial_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    strongest_matching_skills: List[str] = Field(default_factory=list)

    required_skills_coverage_pct: float = Field(default=0.0, ge=0.0, le=100.0)
    eligibility_assessment: EligibilityAssessment
    estimated_selection_potential: str = ""
    selection_stage_assessment: str = ""
    vacancy_difficulty: DifficultyAssessment
    interview_difficulty: float = Field(..., ge=1.0, le=10.0)
    preparation_estimate: PreparationEstimate

    strengths: List[str] = Field(default_factory=list)
    weaknesses: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    application_recommendation: str = ""
    recommendation_rationale: str = ""
    disclaimer: str = (
        "Resume compatibility is not a guaranteed selection probability. "
        "Actual hiring outcomes depend on factors not visible in a resume and job description, "
        "including applicant pool, interviews, and team fit."
    )
