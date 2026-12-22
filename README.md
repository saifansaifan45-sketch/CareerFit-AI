# CareerFit AI

**Know your chances. Prepare smarter. Apply confidently.**

CareerFit AI is an AI-powered job and internship compatibility analyzer built with **Streamlit**, **Plotly**, **Pydantic**, **PyMuPDF**, **python-docx**, and the **Groq API**.

## Features

- Upload Candidate Resume and Job/Internship Description (`PDF`, `DOCX`, `TXT`).
- In-memory document extraction and cleaning (no permanent resume storage).
- Structured LLM analysis via Groq using externalized prompts (`prompts/`) and Pydantic schema validation.
- **Deterministic Python Weighted Scoring Engine**:
  - Technical Skills Match: **35%**
  - Relevant Experience Match: **20%**
  - Project Relevance: **20%**
  - Education Match: **10%**
  - Additional Requirements Match: **15%**
- Clear separation between **Resume Match Score**, **Eligibility Assessment**, **Estimated Selection Potential**, **Vacancy Difficulty**, and **Preparation Time**.
- Interactive Plotly dashboard and downloadable **PDF compatibility report**.

## Configuration

1. Copy `.env.example` to `.env` (already pre-configured in this workspace).
2. Set `GROQ_API_KEY` and `GROQ_MODEL` (default: `llama-3.3-70b-versatile`).

## Run Locally

```bash
streamlit run app.py
```

## Run Tests

```bash
pytest -v
```

## Architecture Notes

All project files are placed directly at the workspace root (`c:\parser-tool\`) so `streamlit run app.py` runs immediately from the workspace directory. PDF report export uses `reportlab` inside `frontend/components.py` to avoid adding extra folders beyond the specified architecture.
