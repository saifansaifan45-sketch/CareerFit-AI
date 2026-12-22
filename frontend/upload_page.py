"""Upload and landing page view for CareerFit AI."""

from __future__ import annotations

from typing import Optional, Tuple

import streamlit as st
from streamlit.runtime.uploaded_file_manager import UploadedFile

from config.settings import get_settings


def render_upload_page() -> Tuple[Optional[UploadedFile], Optional[UploadedFile], bool]:
    """Render the CareerFit AI hero section and dual document upload cards.

    Returns:
        (resume_file, job_file, analyze_clicked)
    """
    settings = get_settings()

    st.markdown(
        """
        <div class="cf-hero">
            <div class="cf-hero-badge">AI Compatibility &amp; Preparation Analysis</div>
            <h1>Your Next Opportunity, Analyzed by AI.</h1>
            <p>
                Understand your job compatibility, discover skill gaps, evaluate vacancy
                difficulty, and prepare smarter with a structured, evidence-based roadmap.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not settings.is_groq_configured():
        st.warning(
            "**Groq API key not configured.** Please set `GROQ_API_KEY` in your `.env` file "
            "and restart the app to enable live AI analysis."
        )

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.markdown(
            """
            <div class="cf-card">
                <h3 style="margin:0 0 0.25rem 0; font-size:1.1rem; color:#0F172A;">
                    1. Upload Your Resume
                </h3>
                <p style="margin:0 0 0.75rem 0; font-size:0.86rem; color:#64748B;">
                    Supported formats: PDF, DOCX, TXT (max 10 MB)
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        resume_file = st.file_uploader(
            "Candidate Resume",
            type=["pdf", "docx", "txt"],
            key="resume_uploader",
            label_visibility="collapsed",
        )
        if resume_file is not None:
            st.caption(f"Ready: **{resume_file.name}** ({resume_file.size / 1024:.1f} KB)")

    with col2:
        st.markdown(
            """
            <div class="cf-card">
                <h3 style="margin:0 0 0.25rem 0; font-size:1.1rem; color:#0F172A;">
                    2. Upload Job Description
                </h3>
                <p style="margin:0 0 0.75rem 0; font-size:0.86rem; color:#64748B;">
                    Supported formats: PDF, DOCX, TXT (max 10 MB)
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        job_file = st.file_uploader(
            "Job or Internship Description",
            type=["pdf", "docx", "txt"],
            key="job_uploader",
            label_visibility="collapsed",
        )
        if job_file is not None:
            st.caption(f"Ready: **{job_file.name}** ({job_file.size / 1024:.1f} KB)")

    st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)
    _, btn_col, _ = st.columns([1.2, 1.6, 1.2])
    with btn_col:
        analyze_clicked = st.button(
            "Analyze My Compatibility",
            type="primary",
            use_container_width=True,
        )

    st.markdown(
        """
        <div class="cf-disclaimer">
            <strong>Important:</strong> Resume compatibility is not a guaranteed selection
            probability. Documents are processed in memory and are not permanently stored.
        </div>
        """,
        unsafe_allow_html=True,
    )

    return resume_file, job_file, analyze_clicked
