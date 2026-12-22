"""LLM-powered vacancy difficulty and preparation roadmap analyzer."""

from __future__ import annotations

import json
from typing import List, Tuple

from pydantic import BaseModel, Field

from modules.difficulty_analysis.preparation_estimator import build_preparation_estimate
from schemas.analysis_schema import DifficultyAssessment, PreparationEstimate, WeeklyPlanItem
from schemas.job_schema import JobAnalysis
from services.groq_service import GroqService
from services.prompt_service import PromptService
from services.response_parser import parse_json_response
from utils.logger import get_logger

logger = get_logger(__name__)


class _DifficultyAndPrepPayload(BaseModel):
    """Internal schema for validating combined difficulty + preparation JSON."""

    overall_difficulty: float = Field(default=5.0, ge=1.0, le=10.0)
    technical_difficulty: float = Field(default=5.0, ge=1.0, le=10.0)
    experience_difficulty: float = Field(default=5.0, ge=1.0, le=10.0)
    interview_difficulty: float = Field(default=5.0, ge=1.0, le=10.0)
    difficulty_label: str = "Moderate"
    evidence_based_factors: List[str] = Field(default_factory=list)
    estimated_factors: List[str] = Field(default_factory=list)
    explanation: str = ""
    minimum_weeks: int = Field(default=1, ge=0, le=52)
    recommended_weeks: int = Field(default=3, ge=0, le=52)
    topics_to_prioritize: List[str] = Field(default_factory=list)
    practical_exercises: List[str] = Field(default_factory=list)
    suggested_projects: List[str] = Field(default_factory=list)
    weekly_study_plan: List[WeeklyPlanItem] = Field(default_factory=list)


class DifficultyAnalyzer:
    """Analyzes vacancy/interview difficulty and generates a tailored preparation estimate."""

    def __init__(
        self,
        groq_service: GroqService,
        prompt_service: PromptService | None = None,
    ) -> None:
        self.groq_service = groq_service
        self.prompt_service = prompt_service or PromptService()

    def analyze(
        self,
        job: JobAnalysis,
        strengths: List[str],
        gap_skills: List[str],
    ) -> Tuple[DifficultyAssessment, PreparationEstimate]:
        """Run difficulty analysis and build both DifficultyAssessment and PreparationEstimate."""
        prompt = self.prompt_service.render(
            "difficulty_analysis.txt",
            job_json=json.dumps(job.model_dump(), indent=2),
            strengths_json=json.dumps(strengths, indent=2),
            gaps_json=json.dumps(gap_skills, indent=2),
        )
        raw_response = self.groq_service.generate_json(prompt)
        payload = parse_json_response(raw_response, _DifficultyAndPrepPayload)

        difficulty = DifficultyAssessment(
            overall_difficulty=round(payload.overall_difficulty, 1),
            technical_difficulty=round(payload.technical_difficulty, 1),
            experience_difficulty=round(payload.experience_difficulty, 1),
            interview_difficulty=round(payload.interview_difficulty, 1),
            difficulty_label=payload.difficulty_label,
            evidence_based_factors=payload.evidence_based_factors,
            estimated_factors=payload.estimated_factors,
            explanation=payload.explanation,
        )
        prep = build_preparation_estimate(payload.model_dump())

        logger.info(
            "Difficulty analyzed: overall=%.1f/10, interview=%.1f/10, prep=%s–%s",
            difficulty.overall_difficulty,
            difficulty.interview_difficulty,
            prep.minimum_estimate_label,
            prep.recommended_estimate_label,
        )
        return difficulty, prep
