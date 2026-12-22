"""Plotly visualization builders for the CareerFit AI results dashboard."""

from __future__ import annotations

import plotly.graph_objects as go

from schemas.analysis_schema import AnalysisReport


def build_compatibility_gauge(score: float) -> go.Figure:
    """Create a radial gauge chart for the overall resume match score."""
    color = "#16A34A" if score >= 80 else ("#2563EB" if score >= 65 else ("#D97706" if score >= 45 else "#DC2626"))
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%", "font": {"size": 36, "color": "#0F172A"}},
            title={"text": "Overall Resume Match", "font": {"size": 15, "color": "#475569"}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#CBD5E1"},
                "bar": {"color": color},
                "bgcolor": "#F1F5F9",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 45], "color": "#FEE2E2"},
                    {"range": [45, 65], "color": "#FEF3C7"},
                    {"range": [65, 80], "color": "#DBEAFE"},
                    {"range": [80, 100], "color": "#DCFCE7"},
                ],
            },
        )
    )
    fig.update_layout(
        height=270,
        margin=dict(l=20, r=20, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif"},
    )
    return fig


def build_category_breakdown_chart(report: AnalysisReport) -> go.Figure:
    """Create a horizontal bar chart showing category-wise match scores."""
    categories = [c.name for c in report.category_scores][::-1]
    scores = [c.score for c in report.category_scores][::-1]
    weights = [f"{int(c.weight * 100)}%" for c in report.category_scores][::-1]

    fig = go.Figure(
        go.Bar(
            x=scores,
            y=[f"{name} ({w})" for name, w in zip(categories, weights)],
            orientation="h",
            marker=dict(
                color=["#4F46E5" if s >= 65 else ("#F59E0B" if s >= 45 else "#EF4444") for s in scores],
                cornerradius=6,
            ),
            text=[f"{s:.1f}%" for s in scores],
            textposition="outside",
        )
    )
    fig.update_layout(
        title={"text": "Category-Wise Score Breakdown", "font": {"size": 15, "color": "#0F172A"}},
        xaxis=dict(range=[0, 112], showgrid=True, gridcolor="#E2E8F0", title="Score (%)"),
        yaxis=dict(title=""),
        height=270,
        margin=dict(l=10, r=20, t=42, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "color": "#334155"},
    )
    return fig


def build_skills_status_chart(report: AnalysisReport) -> go.Figure:
    """Create a stacked bar chart of matched, partial, missing, and unknown skills."""
    counts = {"Matched": 0, "Partial": 0, "Missing": 0, "Unknown": 0}
    for s in report.skill_matches:
        counts[s.status] = counts.get(s.status, 0) + 1

    labels = list(counts.keys())
    values = list(counts.values())
    palette = ["#16A34A", "#F59E0B", "#DC2626", "#94A3B8"]

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=values,
            marker_color=palette,
            text=values,
            textposition="auto",
        )
    )
    fig.update_layout(
        title={"text": "Matched vs Missing Skills", "font": {"size": 15, "color": "#0F172A"}},
        yaxis=dict(title="Skill Count", showgrid=True, gridcolor="#E2E8F0"),
        height=260,
        margin=dict(l=10, r=20, t=42, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "color": "#334155"},
    )
    return fig


def build_difficulty_chart(report: AnalysisReport) -> go.Figure:
    """Create a bar chart summarizing vacancy difficulty metrics (1-10)."""
    diff = report.vacancy_difficulty
    metrics = ["Overall", "Technical", "Experience", "Interview"]
    values = [
        diff.overall_difficulty,
        diff.technical_difficulty,
        diff.experience_difficulty,
        diff.interview_difficulty,
    ]
    fig = go.Figure(
        go.Bar(
            x=metrics,
            y=values,
            marker_color=["#4F46E5", "#2563EB", "#7C3AED", "#0EA5E9"],
            text=[f"{v:.1f}/10" for v in values],
            textposition="outside",
        )
    )
    fig.update_layout(
        title={"text": "Vacancy & Interview Difficulty (1–10)", "font": {"size": 15, "color": "#0F172A"}},
        yaxis=dict(range=[0, 11.5], showgrid=True, gridcolor="#E2E8F0", title="Difficulty"),
        height=260,
        margin=dict(l=10, r=20, t=42, b=30),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, sans-serif", "color": "#334155"},
    )
    return fig
