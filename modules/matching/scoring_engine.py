"""Deterministic weighted scoring engine for CareerFit AI."""

from __future__ import annotations

from typing import List, Tuple

from config.settings import get_settings
from schemas.analysis_schema import CategoryScore, EligibilityAssessment, MatchingEvidence
from utils.helpers import clamp_score


class ScoringEngine:
    """Computes final weighted compatibility score and evidence-based recommendation."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def calculate_overall_score(
        self,
        technical_score: float,
        experience_score: float,
        project_score: float,
        education_score: float,
        additional_score: float,
    ) -> Tuple[float, List[CategoryScore]]:
        """Apply the mandatory weighted formula to produce the overall match score."""
        t = clamp_score(technical_score)
        e = clamp_score(experience_score)
        p = clamp_score(project_score)
        ed = clamp_score(education_score)
        a = clamp_score(additional_score)

        w_t = self.settings.weight_technical
        w_e = self.settings.weight_experience
        w_p = self.settings.weight_projects
        w_ed = self.settings.weight_education
        w_a = self.settings.weight_additional

        overall = clamp_score(t * w_t + e * w_e + p * w_p + ed * w_ed + a * w_a)

        breakdown = [
            CategoryScore(
                name="Technical Skills",
                weight=w_t,
                score=t,
                weighted_contribution=round(t * w_t, 2),
            ),
            CategoryScore(
                name="Relevant Experience",
                weight=w_e,
                score=e,
                weighted_contribution=round(e * w_e, 2),
            ),
            CategoryScore(
                name="Project Relevance",
                weight=w_p,
                score=p,
                weighted_contribution=round(p * w_p, 2),
            ),
            CategoryScore(
                name="Education Match",
                weight=w_ed,
                score=ed,
                weighted_contribution=round(ed * w_ed, 2),
            ),
            CategoryScore(
                name="Additional Requirements",
                weight=w_a,
                score=a,
                weighted_contribution=round(a * w_a, 2),
            ),
        ]
        return overall, breakdown

    @staticmethod
    def build_eligibility_assessment(evidence: MatchingEvidence) -> EligibilityAssessment:
        """Separate mandatory eligibility status from the numeric match score."""
        missing_mandatory = [m for m in evidence.missing_mandatory_qualifications if m.strip()]
        unknowns = [u for u in evidence.unknown_information if u.strip()]

        if missing_mandatory:
            status = "Potential Eligibility Concern"
            notes = (
                "One or more mandatory qualifications could not be confirmed from the resume. "
                "Review these carefully before applying."
            )
        elif unknowns:
            status = "Review Mandatory Requirements"
            notes = (
                "No confirmed eligibility blockers were found, but some details could not be "
                "verified from the provided documents."
            )
        else:
            status = "Eligible (Based on Available Data)"
            notes = (
                "Based on the extracted resume and job description, no mandatory eligibility "
                "blockers were identified."
            )

        return EligibilityAssessment(
            status=status,  # type: ignore[arg-type]
            missing_mandatory=missing_mandatory,
            unknown_items=unknowns,
            notes=notes,
        )

    @staticmethod
    def determine_recommendation(
        overall_score: float,
        eligibility: EligibilityAssessment,
    ) -> Tuple[str, str, str]:
        """Return (application_recommendation, selection_potential, rationale)."""
        if eligibility.status == "Potential Eligibility Concern":
            return (
                "Eligibility Concern – Review Mandatory Requirements",
                "Uncertain (Mandatory Requirements Gap)",
                "Missing or unconfirmed mandatory qualifications can trigger automated screening "
                "rejection even when other skills match well.",
            )

        if overall_score >= 80.0:
            return (
                "Strong Match – Apply",
                "High Relative Potential (Not Guaranteed)",
                "Strong evidence-backed alignment across skills, experience, and projects. "
                "Actual selection still depends on interviews and the applicant pool.",
            )
        if overall_score >= 65.0:
            return (
                "Good Match – Apply and Prepare",
                "Moderate-to-High Relative Potential (Not Guaranteed)",
                "Solid foundation with a few targeted skill gaps. Apply while preparing on the "
                "highlighted missing or partial areas.",
            )
        if overall_score >= 45.0:
            return (
                "Moderate Match – Improve Key Skills",
                "Moderate Relative Potential (Not Guaranteed)",
                "Several core requirements are partially met or missing. Closing key skill gaps "
                "or strengthening relevant projects will improve readiness.",
            )
        return (
            "Low Match – Significant Preparation Required",
            "Lower Relative Potential Currently (Not Guaranteed)",
            "Substantial gaps exist relative to the vacancy requirements. Focus on building "
            "the prioritized foundational skills and relevant projects first.",
        )
