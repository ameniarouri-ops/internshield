# InternShield
Explains warning signs in job and internship offers. **It indicates concern; it does not decide fraud.**

## Problem
Students receive offers that ask for money or sensitive data. This tool shows what to check before replying.

\`\`\`mermaid
flowchart LR
  U[Streamlit] --> A[FastAPI] --> E[Rule engine] --> R[rdap.org]
  A --> D[(PostgreSQL / SQLite)]
  A --> P[PDF]
\`\`\`

## Run (Windows PowerShell)
\`\`\`powershell
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
uvicorn backend.app:app
\`\`\`
In a second terminal:
\`\`\`powershell
.venv\\Scripts\\Activate.ps1
streamlit run frontend/ui.py
\`\`\`

Linux: activate with \`source .venv/bin/activate\`. UI: http://localhost:8501. API docs: http://localhost:8000/docs

Docker: copy \`.env.example\` to \`.env\`, set a password, then \`docker compose up --build\`.

Tests: \`python -m pytest -q\`

## API
\`POST /analyze\` and \`POST /report\` take \`text\`, \`url\`, \`sender\`, and \`company_domain\`. \`GET /history\` lists up to 100 recent summaries; \`DELETE /history\` clears them.

Example request:
\`\`\`json
{"text": "Urgent! Pay a deposit."}
\`\`\`

## Scoring
Points per rule are in \`backend/engine.py\`, counted once each and capped at 100. 0-19 low, 20-49 medium, 50+ high. Weights are design choices, not measured accuracy.

## Security and privacy
Submitted URLs are never fetched; only the domain is sent to rdap.org for an RDAP registration-date lookup. Input sizes are limited. History stores date, score and level, not submitted offer content. No authentication: run locally only.

## Limitations
English with limited French rules; no Arabic support (PDF output replaces unsupported characters). Keyword rules can miss rewording and can misfire. Not evaluated on a labelled real-world dataset. Scores are not probabilities and do not establish fraud.

## Future work
Build a labelled evaluation set, expand French and Arabic rules, and add authentication before any hosted deployment.
