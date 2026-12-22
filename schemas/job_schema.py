"""Pydantic schema representing structured data extracted from a job description."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class JobAnalysis(BaseModel):
    """Structured job or internship vacancy representation extracted by the LLM."""

    company_name: Optional[str] = Field(default=None, description="Hiring company if stated.")
    job_title: str = Field(default="Unknown Role", description="Role title.")
    job_category: str = Field(default="General", description="Role category (e.g., Backend, ML).")
    job_type: str = Field(
        default="Job",
        description="Classification: 'Internship', 'Job', 'Co-op', or 'Unknown'.",
    )
    seniority_level: str = Field(
        default="Unknown",
        description="Entry-level, Intern, Junior, Mid-level, Senior, Lead, or Unknown.",
    )
    experience_required: Optional[str] = Field(
        default=None, description="Required experience description from the posting."
    )
    min_experience_years: Optional[float] = Field(
        default=None, ge=0.0, le=30.0, description="Minimum years required if explicitly stated."
    )
    education_required: List[str] = Field(default_factory=list)
    mandatory_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    optional_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    eligibility_criteria: List[str] = Field(default_factory=list)
    selection_process: List[str] = Field(
        default_factory=list,
        description="Interview rounds or selection criteria only if supported by the posting.",
    )
    domain_knowledge: List[str] = Field(default_factory=list)
    summary: str = Field(default="", description="Concise summary of the vacancy.")
