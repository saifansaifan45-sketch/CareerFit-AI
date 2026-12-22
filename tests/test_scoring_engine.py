"""Tests for deterministic ScoringEngine weighted formula and recommendations."""

from __future__ import annotations

from modules.matching.scoring_engine import ScoringEngine
from schemas.analysis_schema import MatchingEvidence


def test_weighted_scoring_formula() -> None:
    engine = ScoringEngine()
    overall, breakdown = engine.calculate_overall_score(
        technical_score=80.0,
        experience_score=60.0,
        project_score=70.0,
        education_score=100.0,
        additional_score=50.0,
    )
    # 80*0.35 + 60*0.20 + 70*0.20 + 100*0.10 + 50*0.15 = 28 + 12 + 14 + 10 + 7.5 = 71.5
    assert overall == 71.5
    assert len(breakdown) == 5


def test_eligibility_concern_overrides_high_score() -> None:
    engine = ScoringEngine()
    evidence = MatchingEvidence(missing_mandatory_qualifications=["Work authorization"])
    elig = engine.build_eligibility_assessment(evidence)
    rec, _, _ = engine.determine_recommendation(90.0, elig)
    assert elig.status == "Potential Eligibility Concern"
    assert rec == "Eligibility Concern – Review Mandatory Requirements"
