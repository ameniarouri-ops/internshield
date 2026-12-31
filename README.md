# InternShield
Explains warning signs in job and internship offers. **It indicates concern; it does not decide fraud.**

## Problem
Students receive offers that ask for money or sensitive data. This tool shows what to check before replying.

```mermaid
flowchart LR
  U[Streamlit] --> A[FastAPI] --> E[Rule engine] --> R[rdap.org]
  A --> D[(PostgreSQL / SQLite)]
  A --> P[PDF]
```

## Run (Windows PowerShell)
    python -m venv .venv; .venv\\Scripts\\Activate.ps1
    pip install -r requirements.txt
    uvicorn backend.app:app
    streamlit run frontend/ui.py     # second terminal, venv activated

Linux: activate with `source .venv/bin/activate`. UI: http://localhost:8501. API docs: http://localhost:8000/docs

Docker: copy `.env.example` to `.env`, set a password, then `docker compose up --build`.

Tests: `python -m pytest -q`

## API
`POST /analyze` and `POST /report` take `text`, `url`, `sender`, `company_domain`. `GET` / `DELETE` / `history`.

    {\"text\": \"Urgent! Pay a deposit.\"}

## Scoring
Points per rule are in `backend/engine.py`, counted once each and capped at 100. 0-19 low, 20-49 medium, 50+ high. Weights are design choices, not measured accuracy.

## Security and privacy
Submitted URLs are never fetched; only the domain is sent to rdap.org. Input sizes are limited. History stores date, score and level. No authentication: run locally only.

## Limitations
English with little French; no Arabic (PDF replaces unsupported characters). Keyword rules miss rewording and can misfire. Not evaluated on real data.

## Future work
Labelled evaluation set, more French and Arabic rules, authentication.
