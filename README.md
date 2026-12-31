# InternShield — Internship Offer Risk-Review Assistant

[![CI](https://github.com/ameniarouri-ops/internshield/actions/workflows/ci.yml/badge.svg)](https://github.com/ameniarouri-ops/internshield/actions/workflows/ci.yml)

InternShield is an educational web application that helps students inspect internship and job offers for warning signs before responding. It combines a Streamlit interface, a FastAPI service and rule-based analysis, with an optional domain-registration lookup through RDAP.

> **Important:** InternShield is a screening aid, not a fraud detector or legal authority. A risk score is a rule-engine result—not a probability—and cannot prove that an offer or company is fraudulent or legitimate.

## What it does

- Accepts offer text and related sender/company details for analysis.
- Applies transparent rules and assigns a review score and severity band.
- Uses RDAP to retrieve domain-registration metadata; submitted URLs are not fetched as web pages.
- Provides API endpoints for analysis and report generation.
- Provides a Streamlit interface and a history view.
- Supports a Docker Compose setup with PostgreSQL, API and UI services.

## Architecture

```mermaid
flowchart LR
  U[Student] --> UI[Streamlit interface]
  UI --> API[FastAPI service]
  API --> R[Rule engine]
  R --> OUT[Review result]
  API --> RDAP[RDAP domain lookup]
  API --> DB[(PostgreSQL / configured database)]
  API --> PDF[PDF report]
```

The rule weights and score bands are design choices. They are not calibrated against a labelled dataset and should not be interpreted as measured detection accuracy.

## Run locally

Requirements: Python 3.10+.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn backend.app:app --reload
```

In a second terminal:

```powershell
.venv\Scripts\Activate.ps1
streamlit run frontend/ui.py
```

Open the Streamlit URL printed in the terminal (normally `http://localhost:8501`). The FastAPI service normally listens on port 8000; its interactive API documentation is available at `http://localhost:8000/docs`.

On macOS/Linux, activate the environment with `source .venv/bin/activate`.

## Docker Compose

1. Copy `.env.example` to `.env`.
2. Set a strong local `POSTGRES_PASSWORD`.
3. Start the services:

```bash
docker compose up --build
```

The Compose configuration binds the API and UI to loopback addresses, rather than exposing them on every network interface.

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/analyze` | Analyse submitted offer details |
| POST | `/report` | Generate a report from submitted details |
| GET | `/history` | List recent analysis summaries |
| DELETE | `/history` | Clear stored history |

Example request body:

```json
{
  "text": "Urgent! Pay a deposit to secure this internship."
}
```

Check the API schema at `/docs` for the complete request and response models.

## Scoring and interpretation

Rules contribute points once each, with the total capped at 100. The current bands are:

| Score | Label |
|---:|---|
| 0–19 | Low |
| 20–49 | Medium |
| 50–100 | High |

These thresholds are heuristic settings. The score is not a probability, a verified reputation rating or a finding of fraud.

## Tests

Run the test suite from the repository root:

```bash
python -m pytest -q
```

Tests should be run in the same environment used for development. No test result is claimed here unless it is recorded by a completed local or CI run.

## Privacy, security and limitations

- Submitted URLs are not fetched; only the domain is sent to RDAP for a registration-date lookup.
- The application stores a limited analysis history; review the backend configuration and database before using real personal information.
- There is no authentication in the current application. Keep it local or behind appropriate access controls.
- Rule-based checks can miss reworded warning signs and can flag legitimate offers.
- The current rule set has limited English/French coverage and does not provide Arabic-language analysis.
- PDF output has documented character-set limitations.
- No labelled real-world evaluation dataset or measured precision/recall is provided.

Do not upload passports, identity documents, bank details, passwords or other sensitive personal information. Before any public deployment, add authentication, authorization, rate limiting, secure secret management, logging controls and a privacy review.
