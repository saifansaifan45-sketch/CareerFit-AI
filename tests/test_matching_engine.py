"""Tests for MatchingEngine reconciliation and deterministic skill matching."""

from __future__ import annotations

from unittest.mock import MagicMock

from modules.matching.matching_engine import MatchingEngine
from modules.matching.skill_matcher import compute_technical_skill_score, reconcile_skill_matches
from schemas.analysis_schema import MatchingEvidence, SkillMatchDetail
from schemas.job_schema import JobAnalysis
from schemas.resume_schema import ResumeAnalysis


def test_missing_skill_detection_and_reconciliation() -> None:
    resume = ResumeAnalysis(skills=["Python", "SQL"])
    job = JobAnalysis(mandatory_skills=["Python", "Docker"], preferred_skills=["Kubernetes"])
    llm_matches = [
        SkillMatchDetail(skill="Python", classification="Mandatory", status="Matched", evidence="Listed in skills")
    ]
    reconciled = reconcile_skill_matches(resume, job, llm_matches)
    by_name = {m.skill: m for m in reconciled}
    assert by_name["Python"].status == "Matched"
    assert by_name["Docker"].status == "Missing"
    assert by_name["Kubernetes"].status == "Missing"


def test_technical_skill_score_calculation() -> None:
    matches = [
        SkillMatchDetail(skill="Python", classification="Mandatory", status="Matched"),
        SkillMatchDetail(skill="Docker", classification="Mandatory", status="Missing"),
    ]
    tech_score, required_cov, _ = compute_technical_skill_score(matches)
    assert tech_score == 50.0
    assert required_cov == 50.0


def test_matching_engine_score_from_evidence() -> None:
    resume = ResumeAnalysis(skills=["Python", "FastAPI"])
    job = JobAnalysis(job_title="Python Dev", mandatory_skills=["Python", "FastAPI"])
    evidence = MatchingEvidence(
        skill_matches=[
            SkillMatchDetail(skill="Python", classification="Mandatory", status="Matched"),
            SkillMatchDetail(skill="FastAPI", classification="Mandatory", status="Matched"),
        ],
        experience_alignment_score=80.0,
        project_relevance_score=90.0,
        education_alignment_score=100.0,
        additional_requirements_score=70.0,
    )
    engine = MatchingEngine(MagicMock())
    overall, req_cov, cats, _, elig, rec, _, _ = engine.score_from_evidence(resume, job, evidence)
    # 100*0.35 + 80*0.20 + 90*0.20 + 100*0.10 + 70*0.15 = 35 + 16 + 18 + 10 + 10.5 = 89.5
    assert overall == 89.5
    assert req_cov == 100.0
    assert len(cats) == 5
    assert elig.status == "Eligible (Based on Available Data)"
    assert rec == "Strong Match – Apply"
