"""Deterministic skill matching and technical score computation."""

from __future__ import annotations

from typing import Dict, List, Tuple

from schemas.analysis_schema import SkillMatchDetail
from schemas.job_schema import JobAnalysis
from schemas.resume_schema import ResumeAnalysis
from modules.job_analysis.requirement_extractor import classify_job_skills
from modules.resume_analysis.skill_extractor import collect_all_resume_skills
from utils.helpers import clamp_score, normalize_skill


def reconcile_skill_matches(
    resume: ResumeAnalysis,
    job: JobAnalysis,
    llm_matches: List[SkillMatchDetail],
) -> List[SkillMatchDetail]:
    """Ensure every classified job skill appears once in skill_matches.

    Uses LLM evidence where present, and falls back to exact normalized matching
    when a job skill was omitted by the LLM.
    """
    classified = classify_job_skills(job)
    resume_skills_map = {normalize_skill(s): s for s in collect_all_resume_skills(resume)}

    llm_by_key: Dict[str, SkillMatchDetail] = {}
    for detail in llm_matches:
        key = normalize_skill(detail.skill)
        if key and key not in llm_by_key:
            llm_by_key[key] = detail

    reconciled: List[SkillMatchDetail] = []
    for classification in ("Mandatory", "Preferred", "Optional"):
        for skill in classified[classification]:
            key = normalize_skill(skill)
            if key in llm_by_key:
                existing = llm_by_key[key]
                reconciled.append(
                    SkillMatchDetail(
                        skill=skill,
                        classification=classification,  # type: ignore[arg-type]
                        status=existing.status,
                        evidence=existing.evidence,
                        transferable_from=existing.transferable_from,
                    )
                )
            elif key in resume_skills_map:
                reconciled.append(
                    SkillMatchDetail(
                        skill=skill,
                        classification=classification,  # type: ignore[arg-type]
                        status="Matched",
                        evidence=f"Found '{resume_skills_map[key]}' in candidate resume.",
                    )
                )
            else:
                reconciled.append(
                    SkillMatchDetail(
                        skill=skill,
                        classification=classification,  # type: ignore[arg-type]
                        status="Missing",
                        evidence="No matching evidence found in the uploaded resume.",
                    )
                )
    return reconciled


def compute_technical_skill_score(
    skill_matches: List[SkillMatchDetail],
) -> Tuple[float, float, str]:
    """Compute a deterministic technical skill match score (0-100) and required coverage %.

    Weights:
    - Mandatory skills carry weight 1.0
    - Preferred skills carry weight 0.4
    - Optional skills carry weight 0.15

    Status credit:
    - Matched: 1.0
    - Partial (transferable): 0.55
    - Unknown: 0.5 (excluded from penalty assumption where possible)
    - Missing: 0.0

    Returns:
        (technical_score, required_skills_coverage_pct, explanation)
    """
    if not skill_matches:
        return 50.0, 0.0, "No explicit technical skills were extracted from the job description."

    class_weights = {"Mandatory": 1.0, "Preferred": 0.4, "Optional": 0.15}
    status_credits = {"Matched": 1.0, "Partial": 0.55, "Unknown": 0.5, "Missing": 0.0}

    weighted_sum = 0.0
    total_weight = 0.0
    mandatory_total = 0
    mandatory_earned = 0.0
    matched_count = 0
    partial_count = 0
    missing_count = 0

    for item in skill_matches:
        w = class_weights.get(item.classification, 0.5)
        c = status_credits.get(item.status, 0.0)
        weighted_sum += w * c
        total_weight += w

        if item.classification == "Mandatory":
            mandatory_total += 1
            mandatory_earned += 1.0 if item.status == "Matched" else (0.5 if item.status == "Partial" else 0.0)

        if item.status == "Matched":
            matched_count += 1
        elif item.status == "Partial":
            partial_count += 1
        elif item.status == "Missing":
            missing_count += 1

    technical_score = clamp_score((weighted_sum / total_weight) * 100.0) if total_weight > 0 else 0.0
    if mandatory_total > 0:
        required_coverage = clamp_score((mandatory_earned / mandatory_total) * 100.0)
    else:
        required_coverage = technical_score

    explanation = (
        f"Matched {matched_count}, partially matched {partial_count}, and missing {missing_count} "
        f"of {len(skill_matches)} classified skills. Mandatory coverage: {required_coverage:.1f}%."
    )
    return technical_score, required_coverage, explanation
