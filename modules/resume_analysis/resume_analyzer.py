"""LLM-powered resume analyzer using GroqService and PromptService."""

from __future__ import annotations

from config.settings import get_settings
from schemas.resume_schema import ResumeAnalysis
from services.groq_service import GroqService
from services.prompt_service import PromptService
from services.response_parser import parse_json_response
from utils.helpers import deduplicate_preserve_order, truncate_text
from utils.logger import get_logger

logger = get_logger(__name__)


class ResumeAnalyzer:
    """Extracts structured candidate qualifications from cleaned resume text."""

    def __init__(
        self,
        groq_service: GroqService,
        prompt_service: PromptService | None = None,
    ) -> None:
        self.groq_service = groq_service
        self.prompt_service = prompt_service or PromptService()
        self.settings = get_settings()

    def analyze(self, resume_text: str) -> ResumeAnalysis:
        """Analyze resume text and return a validated ResumeAnalysis object."""
        safe_text = truncate_text(resume_text, self.settings.max_text_chars_for_llm)
        prompt = self.prompt_service.render("resume_analysis.txt", resume_text=safe_text)
        raw_response = self.groq_service.generate_json(prompt)
        parsed = parse_json_response(raw_response, ResumeAnalysis)

        # Normalize duplicate skill entries deterministically
        parsed.skills = deduplicate_preserve_order(parsed.skills)
        parsed.programming_languages = deduplicate_preserve_order(parsed.programming_languages)
        parsed.frameworks = deduplicate_preserve_order(parsed.frameworks)
        parsed.tools = deduplicate_preserve_order(parsed.tools)
        parsed.strongest_areas = deduplicate_preserve_order(parsed.strongest_areas)

        logger.info(
            "Resume analyzed: %d skills, %d experience entries, %d projects.",
            len(parsed.skills),
            len(parsed.experience),
            len(parsed.projects),
        )
        return parsed
