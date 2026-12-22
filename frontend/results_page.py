"""Results dashboard view rendering the complete CareerFit AI report."""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from frontend.components import (
    generate_pdf_report,
    render_metric_card,
    render_skill_chips,
)
from frontend.dashboard import (
    build_category_breakdown_chart,
    build_compatibility_gauge,
    build_difficulty_chart,
    build_skills_status_chart,
)
from schemas.analysis_schema import AnalysisReport


def render_results_page(report: AnalysisReport) -> None:
    """Render the complete analysis dashboard with metrics, charts, and PDF export."""
    # Top action bar
    top_l, top_r = st.columns([3, 1.2])
    with top_l:
        st.markdown(
            f"### Compatibility Report: **{html.escape(report.job.job_title)}**"
            + (f" at **{html.escape(report.job.company_name)}**" if report.job.company_name else "")
        )
        st.caption(
            f"Candidate: {report.resume.candidate_name or 'Not specified'}  •  "
            f"Type: {report.job.job_type}  •  "
            f"Eligibility: **{report.eligibility_assessment.status}**"
        )
    with top_r:
        pdf_bytes = generate_pdf_report(report)
        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name="careerfit_ai_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

    # Recommendation banner
    st.markdown(
        f"""
        <div class="cf-rec-banner">
            <h3>{html.escape(report.application_recommendation)}</h3>
            <p><strong>Estimated Selection Potential:</strong> {html.escape(report.estimated_selection_potential)}<br/>
            {html.escape(report.recommendation_rationale)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 5 Core KPI Cards
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_metric_card(
            "Overall Match",
            f"{report.overall_match_score:.1f}%",
            "Weighted deterministic score",
        )
    with c2:
        render_metric_card(
            "Technical Skills",
            f"{report.technical_score:.1f}%",
            f"Mandatory: {report.required_skills_coverage_pct:.1f}%",
        )
    with c3:
        render_metric_card(
            "Experience Match",
            f"{report.experience_score:.1f}%",
            f"Projects: {report.project_score:.1f}%",
        )
    with c4:
        render_metric_card(
            "Vacancy Difficulty",
            f"{report.vacancy_difficulty.overall_difficulty:.1f}/10",
            report.vacancy_difficulty.difficulty_label,
        )
    with c5:
        render_metric_card(
            "Preparation Time",
            report.preparation_estimate.recommended_estimate_label,
            f"Min: {report.preparation_estimate.minimum_estimate_label}",
        )

    st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)

    # Primary Charts Row
    ch1, ch2 = st.columns([1, 1.35])
    with ch1:
        st.plotly_chart(build_compatibility_gauge(report.overall_match_score), use_container_width=True)
    with ch2:
        st.plotly_chart(build_category_breakdown_chart(report), use_container_width=True)

    ch3, ch4 = st.columns(2)
    with ch3:
        st.plotly_chart(build_skills_status_chart(report), use_container_width=True)
    with ch4:
        st.plotly_chart(build_difficulty_chart(report), use_container_width=True)

    # Detailed tabs
    tab_skills, tab_profile, tab_difficulty, tab_prep, tab_eligibility = st.tabs(
        [
            "Skill Gap Analysis",
            "Profile & Job Summary",
            "Difficulty Analysis",
            "Preparation Roadmap",
            "Eligibility & Recommendation",
        ]
    )

    with tab_skills:
        sc1, sc2, sc3 = st.columns(3)
        with sc1:
            st.markdown("**Matched Skills**")
            render_skill_chips(report.matched_skills, "matched")
        with sc2:
            st.markdown("**Partial / Transferable Skills**")
            render_skill_chips(report.partial_skills, "partial")
        with sc3:
            st.markdown("**Missing Skills**")
            render_skill_chips(report.missing_skills, "missing")

        if report.skill_matches:
            st.markdown("#### Detailed Skill Evidence")
            df = pd.DataFrame(
                [
                    {
                        "Skill": s.skill,
                        "Classification": s.classification,
                        "Status": s.status,
                        "Evidence / Note": s.evidence,
                    }
                    for s in report.skill_matches
                ]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)

    with tab_profile:
        p1, p2 = st.columns(2)
        with p1:
            st.markdown("#### Candidate Profile")
            st.write(report.resume.summary or "No summary extracted.")
            if report.resume.strongest_areas:
                st.markdown("**Strongest Areas**")
                for area in report.resume.strongest_areas:
                    st.markdown(f"- {area}")
            if report.resume.education:
                st.markdown("**Education**")
                for ed in report.resume.education:
                    st.markdown(
                        f"- {ed.degree}"
                        + (f" in {ed.field_of_study}" if ed.field_of_study else "")
                        + (f" — {ed.institution}" if ed.institution else "")
                    )
        with p2:
            st.markdown("#### Job Requirements")
            st.write(report.job.summary or "No summary extracted.")
            if report.job.experience_required:
                st.markdown(f"**Experience Required:** {report.job.experience_required}")
            if report.job.education_required:
                st.markdown("**Education Required:** " + ", ".join(report.job.education_required))
            if report.job.responsibilities:
                st.markdown("**Key Responsibilities**")
                for resp in report.job.responsibilities[:6]:
                    st.markdown(f"- {resp}")

    with tab_difficulty:
        diff = report.vacancy_difficulty
        st.write(diff.explanation)
        d1, d2 = st.columns(2)
        with d1:
            st.markdown("**Evidence-Based Factors (from Job Description)**")
            for f in diff.evidence_based_factors:
                st.markdown(f"- {f}")
        with d2:
            st.markdown("**Estimated Factors (Inferred Considerations)**")
            for f in diff.estimated_factors:
                st.markdown(f"- {f}")

    with tab_prep:
        prep = report.preparation_estimate
        st.markdown(
            f"**Minimum Estimate:** {prep.minimum_estimate_label}  |  "
            f"**Recommended Estimate:** {prep.recommended_estimate_label}"
        )
        pr1, pr2 = st.columns(2)
        with pr1:
            st.markdown("**Topics to Prioritize**")
            for t in prep.topics_to_prioritize:
                st.markdown(f"- {t}")
        with pr2:
            st.markdown("**Suggested Projects**")
            for proj in prep.suggested_projects:
                st.markdown(f"- {proj}")
        if prep.weekly_study_plan:
            st.markdown("#### Weekly Study Plan")
            for week in prep.weekly_study_plan:
                with st.expander(f"{week.week}: {week.focus_area}", expanded=True):
                    if week.topics:
                        st.markdown("**Topics:** " + ", ".join(week.topics))
                    if week.practical_exercise:
                        st.markdown(f"**Practical Exercise:** {week.practical_exercise}")
        st.caption(prep.disclaimer)

    with tab_eligibility:
        st.markdown(f"**Eligibility Status:** {report.eligibility_assessment.status}")
        st.write(report.eligibility_assessment.notes)
        if report.eligibility_assessment.missing_mandatory:
            st.error(
                "**Missing Mandatory Qualifications:** "
                + ", ".join(report.eligibility_assessment.missing_mandatory)
            )
        if report.eligibility_assessment.unknown_items:
            st.warning(
                "**Could Not Be Verified:** "
                + ", ".join(report.eligibility_assessment.unknown_items)
            )
        if report.selection_stage_assessment:
            st.markdown("#### Potential Selection-Stage Assessment")
            st.write(report.selection_stage_assessment)
        st.markdown("#### Score Explanations")
        for cat in report.category_scores:
            st.markdown(f"- **{cat.name} ({cat.score:.1f}%, weight {int(cat.weight * 100)}%):** {cat.explanation}")

    st.markdown(
        f"""
        <div class="cf-disclaimer">
            <strong>Disclaimer:</strong> {html.escape(report.disclaimer)}
        </div>
        """,
        unsafe_allow_html=True,
    )
