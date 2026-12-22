"""Custom CSS styling for CareerFit AI's modern light SaaS dashboard."""

from __future__ import annotations

import streamlit as st


CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    .stApp {
        background: linear-gradient(180deg, #F8FAFC 0%, #F1F5F9 100%);
        color: #0F172A;
    }

    .block-container {
        max-width: 1180px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    /* Header bar */
    .cf-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.9rem 1.4rem;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        margin-bottom: 1.75rem;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
    }

    .cf-brand {
        font-size: 1.35rem;
        font-weight: 800;
        background: linear-gradient(135deg, #4F46E5 0%, #2563EB 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.02em;
    }

    .cf-tagline {
        font-size: 0.85rem;
        color: #64748B;
        font-weight: 500;
    }

    /* Hero section */
    .cf-hero {
        text-align: center;
        padding: 2.2rem 1.5rem 1.8rem 1.5rem;
        background: linear-gradient(135deg, #EEF2FF 0%, #FFFFFF 55%, #EFF6FF 100%);
        border: 1px solid #E0E7FF;
        border-radius: 20px;
        margin-bottom: 1.75rem;
    }

    .cf-hero-badge {
        display: inline-block;
        padding: 0.3rem 0.85rem;
        background: #FFFFFF;
        border: 1px solid #C7D2FE;
        color: #4338CA;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-bottom: 0.9rem;
    }

    .cf-hero h1 {
        font-size: 2.25rem;
        font-weight: 800;
        color: #0F172A;
        letter-spacing: -0.03em;
        margin: 0 0 0.75rem 0;
        line-height: 1.2;
    }

    .cf-hero p {
        font-size: 1.05rem;
        color: #475569;
        max-width: 680px;
        margin: 0 auto;
        line-height: 1.6;
    }

    /* Card surface */
    .cf-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 1.35rem 1.5rem;
        box-shadow: 0 2px 12px rgba(15, 23, 42, 0.04);
        margin-bottom: 1rem;
    }

    .cf-metric-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 1.15rem 1.2rem;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        height: 100%;
    }

    .cf-metric-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: #64748B;
        margin-bottom: 0.35rem;
    }

    .cf-metric-value {
        font-size: 1.65rem;
        font-weight: 800;
        color: #0F172A;
        line-height: 1.2;
    }

    .cf-metric-sub {
        font-size: 0.8rem;
        color: #64748B;
        margin-top: 0.25rem;
    }

    /* Status chips */
    .cf-chip {
        display: inline-block;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        margin: 0.18rem 0.22rem 0.18rem 0;
    }

    .cf-chip-matched { background: #DCFCE7; color: #166534; border: 1px solid #BBF7D0; }
    .cf-chip-partial { background: #FEF3C7; color: #92400E; border: 1px solid #FDE68A; }
    .cf-chip-missing { background: #FEE2E2; color: #991B1B; border: 1px solid #FECACA; }
    .cf-chip-neutral { background: #EEF2FF; color: #3730A3; border: 1px solid #C7D2FE; }

    /* Recommendation banner */
    .cf-rec-banner {
        background: linear-gradient(135deg, #4F46E5 0%, #2563EB 100%);
        color: #FFFFFF;
        border-radius: 16px;
        padding: 1.35rem 1.6rem;
        margin: 1rem 0 1.4rem 0;
        box-shadow: 0 6px 20px rgba(79, 70, 229, 0.22);
    }

    .cf-rec-banner h3 {
        margin: 0 0 0.35rem 0;
        font-size: 1.25rem;
        font-weight: 700;
        color: #FFFFFF;
    }

    .cf-rec-banner p {
        margin: 0;
        font-size: 0.94rem;
        color: #E0E7FF;
        line-height: 1.5;
    }

    /* Disclaimer box */
    .cf-disclaimer {
        background: #FFFBEB;
        border: 1px solid #FDE68A;
        border-left: 4px solid #F59E0B;
        border-radius: 10px;
        padding: 0.85rem 1.1rem;
        font-size: 0.85rem;
        color: #78350F;
        margin-top: 1rem;
    }

    /* Primary button styling */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #4F46E5 0%, #2563EB 100%);
        color: #FFFFFF;
        border: none;
        border-radius: 12px;
        padding: 0.7rem 1.6rem;
        font-weight: 600;
        font-size: 1rem;
        box-shadow: 0 4px 14px rgba(79, 70, 229, 0.28);
        transition: opacity 0.15s ease;
    }

    div.stButton > button[kind="primary"]:hover {
        opacity: 0.92;
        color: #FFFFFF;
        border: none;
    }

    /* Hide default Streamlit footer */
    footer { visibility: hidden; }
</style>
"""


def inject_styles() -> None:
    """Inject CareerFit AI custom CSS into the Streamlit page."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
