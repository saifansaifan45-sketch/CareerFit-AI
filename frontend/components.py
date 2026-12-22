"""Reusable UI components and PDF report generator for CareerFit AI."""

from __future__ import annotations

import html
import io
from typing import Iterable

import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from config.settings import get_settings
from schemas.analysis_schema import AnalysisReport


def render_header() -> None:
    """Render the top CareerFit AI header bar."""
    settings = get_settings()
    st.markdown(
        f"""
        <div class="cf-header">
            <div>
                <div class="cf-brand">CareerFit AI</div>
                <div class="cf-tagline">{html.escape(settings.app_tagline)}</div>
            </div>
            <div style="font-size:0.82rem; color:#64748B; font-weight:500;">
                AI-Powered Job &amp; Internship Compatibility Analyzer
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_card(label: str, value: str, subtitle: str = "") -> None:
    """Render a styled KPI metric card."""
    sub_html = f'<div class="cf-metric-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="cf-metric-card">
            <div class="cf-metric-label">{html.escape(label)}</div>
            <div class="cf-metric-value">{html.escape(value)}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_skill_chips(skills: Iterable[str], variant: str = "neutral") -> None:
    """Render a group of pill chips for skills."""
    items = [s for s in skills if s]
    if not items:
        st.caption("None identified.")
        return
    cls = {
        "matched": "cf-chip-matched",
        "partial": "cf-chip-partial",
        "missing": "cf-chip-missing",
        "neutral": "cf-chip-neutral",
    }.get(variant, "cf-chip-neutral")
    chips_html = "".join(f'<span class="cf-chip {cls}">{html.escape(s)}</span>' for s in items)
    st.markdown(chips_html, unsafe_allow_html=True)


def generate_pdf_report(report: AnalysisReport) -> bytes:
    """Generate a downloadable PDF compatibility report in memory using ReportLab."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=42,
        leftMargin=42,
        topMargin=42,
        bottomMargin=42,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CFTitle",
        parent=styles["Heading1"],
        fontSize=20,
        textColor=colors.HexColor("#4F46E5"),
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "CFH2",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#0F172A"),
        spaceBefore=12,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "CFBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#334155"),
    )

    story = []
    story.append(Paragraph("CareerFit AI — Compatibility Report", title_style))
    story.append(
        Paragraph(
            f"Candidate: {html.escape(report.resume.candidate_name or 'Not Specified')} | "
            f"Role: {html.escape(report.job.job_title)} | "
            f"Company: {html.escape(report.job.company_name or 'Not Specified')}",
            body_style,
        )
    )
    story.append(Spacer(1, 10))

    # Summary Table
    summary_data = [
        ["Metric", "Result"],
        ["Overall Resume Match Score", f"{report.overall_match_score:.1f}%"],
        ["Required Skills Coverage", f"{report.required_skills_coverage_pct:.1f}%"],
        ["Eligibility Assessment", report.eligibility_assessment.status],
        ["Vacancy Difficulty", f"{report.vacancy_difficulty.overall_difficulty:.1f} / 10"],
        ["Interview Difficulty", f"{report.interview_difficulty:.1f} / 10"],
        [
            "Preparation Estimate",
            f"{report.preparation_estimate.minimum_estimate_label} to "
            f"{report.preparation_estimate.recommended_estimate_label}",
        ],
        ["Application Recommendation", report.application_recommendation],
    ]
    tbl = Table(summary_data, colWidths=[210, 315])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4F46E5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(tbl)
    story.append(Spacer(1, 10))

    # Category Score Breakdown
    story.append(Paragraph("Category Score Breakdown", h2_style))
    cat_rows = [["Category", "Weight", "Score", "Weighted"]]
    for cat in report.category_scores:
        cat_rows.append(
            [
                cat.name,
                f"{int(cat.weight * 100)}%",
                f"{cat.score:.1f}%",
                f"{cat.weighted_contribution:.1f}",
            ]
        )
    cat_tbl = Table(cat_rows, colWidths=[220, 80, 100, 125])
    cat_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(cat_tbl)

    # Skills
    story.append(Paragraph("Matched Skills", h2_style))
    story.append(
        Paragraph(
            html.escape(", ".join(report.matched_skills) or "None identified."),
            body_style,
        )
    )
    story.append(Paragraph("Missing Skills", h2_style))
    story.append(
        Paragraph(
            html.escape(", ".join(report.missing_skills) or "None identified."),
            body_style,
        )
    )

    # Roadmap
    story.append(Paragraph("Prioritized Study Topics", h2_style))
    for topic in report.preparation_estimate.topics_to_prioritize[:8]:
        story.append(Paragraph(f"• {html.escape(topic)}", body_style))

    # Disclaimer
    story.append(Spacer(1, 14))
    story.append(Paragraph(f"Note: {html.escape(report.disclaimer)}", body_style))

    doc.build(story)
    return buffer.getvalue()
