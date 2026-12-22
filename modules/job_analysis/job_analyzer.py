"""LLM-powered job description analyzer using GroqService and PromptService."""

from __future__ import annotations

from config.settings import get_settings
from modules.job_analysis.requirement_extractor import classify_job_skills
from schemas.job_schema import JobAnalysis
from services.groq_service import GroqService
from services.prompt_service import PromptService
from services.response_parser import parse_json_response
from utils.helpers import truncate_text
from utils.logger import get_logger

logger = get_logger(__name__)


class JobAnalyzer:
    """Extracts structured requirements and criteria from cleaned job description text."""

    def __init__(
        self,
        groq_service: GroqService,
        prompt_service: PromptService | None = None,
    ) -> None:
        self.groq_service = groq_service
        self.prompt_service = prompt_service or PromptService()
        self.settings = get_settings()

    def analyze(self, job_text: str) -> JobAnalysis:
        """Analyze job description text and return a validated JobAnalysis object."""
        safe_text = truncate_text(job_text, self.settings.max_text_chars_for_llm)
        prompt = self.prompt_service.render("job_analysis.txt", job_text=safe_text)
        raw_response = self.groq_service.generate_json(prompt)
        parsed = parse_json_response(raw_response, JobAnalysis)

        classified = classify_job_skills(parsed)
        parsed.mandatory_skills = classified["Mandatory"]
        parsed.preferred_skills = classified["Preferred"]
        parsed.optional_skills = classified["Optional"]

        logger.info(
            "Job analyzed: '%s' (%d mandatory, %d preferred skills).",
            parsed.job_title,
            len(parsed.mandatory_skills),
            len(parsed.preferred_skills),
        )
        return parsed
