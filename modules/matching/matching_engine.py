"""Orchestrates LLM matching evidence extraction and deterministic Python scoring."""

from __future__ import annotations

import json
from typing import List, Tuple

from modules.matching.scoring_engine import ScoringEngine
from modules.matching.skill_matcher import compute_technical_skill_score, reconcile_skill_matches
from schemas.analysis_schema import CategoryScore, EligibilityAssessment, MatchingEvidence, SkillMatchDetail
from schemas.job_schema import JobAnalysis
from schemas.resume_schema import ResumeAnalysis
from services.groq_service import GroqService
from services.prompt_service import PromptService
from services.response_parser import parse_json_response
from utils.helpers import clamp_score
from utils.logger import get_logger

logger = get_logger(__name__)


class MatchingEngine:
    """Combines LLM evidence extraction with deterministic scoring."""

    def __init__(
        self,
        groq_service: GroqService,
        prompt_service: PromptService | None = None,
        scoring_engine: ScoringEngine | None = None,
    ) -> None:
        self.groq_service = groq_service
        self.prompt_service = prompt_service or PromptService()
        self.scoring_engine = scoring_engine or ScoringEngine()

    def extract_evidence(self, resume: ResumeAnalysis, job: JobAnalysis) -> MatchingEvidence:
        """Ask Groq for structured matching evidence (no final score generation)."""
        prompt = self.prompt_service.render(
            "matching_analysis.txt",
            resume_json=json.dumps(resume.model_dump(), indent=2),
            job_json=json.dumps(job.model_dump(), indent=2),
        )
        raw_response = self.groq_service.generate_json(prompt)
        return parse_json_response(raw_response, MatchingEvidence)

    def score_from_evidence(
        self,
        resume: ResumeAnalysis,
        job: JobAnalysis,
        evidence: MatchingEvidence,
    ) -> Tuple[
        float,
        float,
        List[CategoryScore],
        List[SkillMatchDetail],
        EligibilityAssessment,
        str,
        str,
        str,
    ]:
        """Compute all deterministic scores and assessments from validated evidence."""
        reconciled_skills = reconcile_skill_matches(resume, job, evidence.skill_matches)
        tech_score, required_coverage, tech_explanation = compute_technical_skill_score(
            reconciled_skills
        )

        overall_score, category_scores = self.scoring_engine.calculate_overall_score(
            technical_score=tech_score,
            experience_score=clamp_score(evidence.experience_alignment_score),
            project_score=clamp_score(evidence.project_relevance_score),
            education_score=clamp_score(evidence.education_alignment_score),
            additional_score=clamp_score(evidence.additional_requirements_score),
        )

        explanations = [
            tech_explanation,
            evidence.experience_rationale,
            evidence.project_rationale,
            evidence.education_rationale,
            evidence.additional_rationale,
        ]
        for cat, exp in zip(category_scores, explanations):
            cat.explanation = exp or ""

        eligibility = self.scoring_engine.build_eligibility_assessment(evidence)
        recommendation, selection_potential, rationale = (
            self.scoring_engine.determine_recommendation(overall_score, eligibility)
        )

        logger.info(
            "Deterministic match computed: overall=%.1f%%, technical=%.1f%%, eligibility=%s",
            overall_score,
            tech_score,
            eligibility.status,
        )
        return (
            overall_score,
            required_coverage,
            category_scores,
            reconciled_skills,
            eligibility,
            recommendation,
            selection_potential,
            rationale,
        )
