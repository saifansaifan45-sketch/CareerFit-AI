"""CareerFit AI — Streamlit Application Entry Point."""

from __future__ import annotations

import streamlit as st

from frontend.components import render_header
from frontend.results_page import render_results_page
from frontend.styles import inject_styles
from frontend.upload_page import render_upload_page
from modules.difficulty_analysis.difficulty_analyzer import DifficultyAnalyzer
from modules.document_processing.document_parser import DocumentParser
from modules.document_processing.docx_extractor import DOCXExtractionError
from modules.document_processing.pdf_extractor import PDFExtractionError
from modules.job_analysis.job_analyzer import JobAnalyzer
from modules.matching.matching_engine import MatchingEngine
from modules.resume_analysis.resume_analyzer import ResumeAnalyzer
from schemas.analysis_schema import AnalysisReport
from services.groq_service import GroqAPIError, GroqService
from services.response_parser import ResponseParseError
from utils.logger import get_logger
from utils.validators import DocumentValidationError

logger = get_logger(__name__)


def run_analysis_pipeline(
    resume_bytes: bytes,
    resume_name: str,
    job_bytes: bytes,
    job_name: str,
) -> AnalysisReport:
    """Execute the full CareerFit AI analysis workflow end-to-end."""
    parser = DocumentParser()
    resume_doc = parser.parse(resume_bytes, resume_name)
    job_doc = parser.parse(job_bytes, job_name)

    groq_service = GroqService()
    resume_analyzer = ResumeAnalyzer(groq_service)
    job_analyzer = JobAnalyzer(groq_service)
    matching_engine = MatchingEngine(groq_service)
    difficulty_analyzer = DifficultyAnalyzer(groq_service)

    resume_data = resume_analyzer.analyze(resume_doc.text)
    job_data = job_analyzer.analyze(job_doc.text)

    evidence = matching_engine.extract_evidence(resume_data, job_data)
    (
        overall_score,
        required_coverage,
        category_scores,
        reconciled_skills,
        eligibility,
        recommendation,
        selection_potential,
        rationale,
    ) = matching_engine.score_from_evidence(resume_data, job_data, evidence)

    matched = [s.skill for s in reconciled_skills if s.status == "Matched"]
    partial = [s.skill for s in reconciled_skills if s.status == "Partial"]
    missing = [s.skill for s in reconciled_skills if s.status == "Missing"]
    strongest_matching = [
        s.skill
        for s in reconciled_skills
        if s.status == "Matched" and s.classification == "Mandatory"
    ] or matched[:5]

    difficulty, prep_estimate = difficulty_analyzer.analyze(
        job=job_data,
        strengths=evidence.strengths or resume_data.strongest_areas,
        gap_skills=missing + partial,
    )

    return AnalysisReport(
        resume=resume_data,
        job=job_data,
        overall_match_score=overall_score,
        technical_score=category_scores[0].score,
        experience_score=category_scores[1].score,
        project_score=category_scores[2].score,
        education_score=category_scores[3].score,
        additional_score=category_scores[4].score,
        category_scores=category_scores,
        skill_matches=reconciled_skills,
        matched_skills=matched,
        partial_skills=partial,
        missing_skills=missing,
        strongest_matching_skills=strongest_matching,
        required_skills_coverage_pct=required_coverage,
        eligibility_assessment=eligibility,
        estimated_selection_potential=selection_potential,
        selection_stage_assessment=evidence.selection_stage_assessment,
        vacancy_difficulty=difficulty,
        interview_difficulty=difficulty.interview_difficulty,
        preparation_estimate=prep_estimate,
        strengths=evidence.strengths,
        weaknesses=evidence.weaknesses,
        recommendations=prep_estimate.topics_to_prioritize[:5],
        application_recommendation=recommendation,
        recommendation_rationale=rationale,
    )


def main() -> None:
    """Configure Streamlit and route between Home, How It Works, and About views."""
    st.set_page_config(
        page_title="CareerFit AI — Job & Internship Compatibility Analyzer",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    inject_styles()
    render_header()

    nav_home, nav_how, nav_about = st.tabs(["Home", "How It Works", "About"])

    with nav_home:
        resume_file, job_file, analyze_clicked = render_upload_page()

        if analyze_clicked:
            if resume_file is None or job_file is None:
                st.error("Please upload both a **Resume** and a **Job Description** to proceed.")
            else:
                with st.spinner("Analyzing documents with CareerFit AI (Groq LLM + Deterministic Scoring)..."):
                    try:
                        report = run_analysis_pipeline(
                            resume_bytes=resume_file.getvalue(),
                            resume_name=resume_file.name,
                            job_bytes=job_file.getvalue(),
                            job_name=job_file.name,
                        )
                        st.session_state["analysis_report"] = report
                    except (DocumentValidationError, PDFExtractionError, DOCXExtractionError) as exc:
                        st.error(f"Document Error: {exc}")
                    except GroqAPIError as exc:
                        st.error(f"AI Service Error: {exc}")
                    except ResponseParseError as exc:
                        st.error(f"Response Validation Error: {exc}")
                    except Exception as exc:
                        logger.error("Unexpected error during analysis: %s", type(exc).__name__)
                        st.error("An unexpected error occurred during analysis. Please try again.")

        if "analysis_report" in st.session_state:
            st.markdown("---")
            render_results_page(st.session_state["analysis_report"])

    with nav_how:
        st.markdown("### How CareerFit AI Works")
        st.markdown(
            """
            1. **Upload Documents:** Provide your Resume and the target Job/Internship Description (PDF, DOCX, or TXT).
            2. **In-Memory Extraction:** Text is extracted locally using PyMuPDF and python-docx, cleaned, and validated.
            3. **Structured AI Analysis:** Groq analyzes both documents separately into validated Pydantic schemas.
            4. **Deterministic Weighted Scoring:** Python calculates your exact match score:
               - Technical Skills: **35%**
               - Relevant Experience: **20%**
               - Project Relevance: **20%**
               - Education Match: **10%**
               - Additional Requirements: **15%**
            5. **Difficulty & Preparation Roadmap:** Evaluates vacancy/interview difficulty (1–10) and builds a study plan.
            6. **Dashboard & PDF Export:** View interactive charts and download a shareable PDF report.
            """
        )

    with nav_about:
        st.markdown("### About CareerFit AI")
        st.write(
            "CareerFit AI is an AI-powered job and internship compatibility analyzer built with "
            "Streamlit, Plotly, Pydantic, PyMuPDF, python-docx, and the Groq API. "
            "Resume compatibility is an indicator of alignment—never a guaranteed hiring outcome."
        )


if __name__ == "__main__":
    main()
