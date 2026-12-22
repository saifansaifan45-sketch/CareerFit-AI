"""Pydantic schema representing structured data extracted from a candidate resume."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


class EducationEntry(BaseModel):
    """Represents a single educational qualification."""

    degree: str = Field(default="Unknown", description="Degree or qualification name.")
    institution: Optional[str] = Field(default=None, description="School or university name.")
    field_of_study: Optional[str] = Field(default=None, description="Major or specialization.")
    graduation_year: Optional[str] = Field(default=None, description="Graduation year if listed.")
    gpa_or_grade: Optional[str] = Field(default=None, description="GPA or grade if listed.")


class ExperienceEntry(BaseModel):
    """Represents a work or internship experience entry."""

    role: str = Field(default="Unknown Role", description="Job or internship title.")
    company: Optional[str] = Field(default=None, description="Employer or organization.")
    duration: Optional[str] = Field(default=None, description="Duration or date range.")
    is_internship: bool = Field(default=False, description="Whether this role was an internship.")
    highlights: List[str] = Field(default_factory=list, description="Key responsibilities/results.")
    technologies: List[str] = Field(default_factory=list, description="Technologies used.")


class ProjectEntry(BaseModel):
    """Represents a project listed on the resume."""

    name: str = Field(default="Unnamed Project", description="Project title.")
    description: str = Field(default="", description="Concise summary of the project.")
    technologies: List[str] = Field(default_factory=list, description="Technologies used.")
    highlights: List[str] = Field(default_factory=list, description="Notable outcomes or features.")


class ResumeAnalysis(BaseModel):
    """Structured resume representation extracted by the LLM."""

    candidate_name: Optional[str] = Field(default=None, description="Candidate name if available.")
    summary: str = Field(
        default="",
        description="Objective summary grounded strictly in the resume text.",
    )
    total_experience_years: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=60.0,
        description="Estimated total professional experience years if determinable.",
    )
    education: List[EducationEntry] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list, description="General & technical skills.")
    programming_languages: List[str] = Field(default_factory=list)
    frameworks: List[str] = Field(default_factory=list)
    tools: List[str] = Field(default_factory=list)
    experience: List[ExperienceEntry] = Field(default_factory=list)
    projects: List[ProjectEntry] = Field(default_factory=list)
    certifications: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    strongest_areas: List[str] = Field(default_factory=list)
