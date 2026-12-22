"""Helper for normalizing preparation-time estimates and weekly study plans."""

from __future__ import annotations

from typing import Any, Dict, List

from schemas.analysis_schema import PreparationEstimate, WeeklyPlanItem


def _weeks_label(weeks: int) -> str:
    if weeks <= 0:
        return "Ready to apply (< 1 week review)"
    if weeks == 1:
        return "~1 week"
    return f"~{weeks} weeks"


def build_preparation_estimate(raw_payload: Dict[str, Any]) -> PreparationEstimate:
    """Validate and construct a PreparationEstimate from analyzed LLM payload."""
    min_weeks = max(0, int(raw_payload.get("minimum_weeks", 1)))
    rec_weeks = max(min_weeks, int(raw_payload.get("recommended_weeks", max(2, min_weeks))))

    weekly_items: List[WeeklyPlanItem] = []
    for idx, item in enumerate(raw_payload.get("weekly_study_plan", []), start=1):
        if isinstance(item, dict):
            weekly_items.append(
                WeeklyPlanItem(
                    week=str(item.get("week") or f"Week {idx}"),
                    focus_area=str(item.get("focus_area") or "Targeted Preparation"),
                    topics=[str(t) for t in item.get("topics", []) if t],
                    practical_exercise=str(item.get("practical_exercise") or ""),
                )
            )

    return PreparationEstimate(
        minimum_weeks=min_weeks,
        recommended_weeks=rec_weeks,
        minimum_estimate_label=_weeks_label(min_weeks),
        recommended_estimate_label=_weeks_label(rec_weeks),
        topics_to_prioritize=[str(t) for t in raw_payload.get("topics_to_prioritize", []) if t],
        practical_exercises=[str(e) for e in raw_payload.get("practical_exercises", []) if e],
        suggested_projects=[str(p) for p in raw_payload.get("suggested_projects", []) if p],
        weekly_study_plan=weekly_items,
    )
