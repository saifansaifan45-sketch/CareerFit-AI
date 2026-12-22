"""Helpers for organizing and deduplicating job skill requirements."""

from __future__ import annotations

from typing import Dict, List

from schemas.job_schema import JobAnalysis
from utils.helpers import deduplicate_preserve_order


def classify_job_skills(job: JobAnalysis) -> Dict[str, List[str]]:
    """Return deduplicated mandatory, preferred, and optional skill lists.

    Ensures a skill listed as mandatory is not duplicated as preferred/optional.
    """
    mandatory = deduplicate_preserve_order(job.mandatory_skills)
    mandatory_keys = {s.lower() for s in mandatory}

    preferred = [
        s for s in deduplicate_preserve_order(job.preferred_skills) if s.lower() not in mandatory_keys
    ]
    preferred_keys = {s.lower() for s in preferred}

    optional = [
        s
        for s in deduplicate_preserve_order(job.optional_skills)
        if s.lower() not in mandatory_keys and s.lower() not in preferred_keys
    ]

    return {
        "Mandatory": mandatory,
        "Preferred": preferred,
        "Optional": optional,
    }
