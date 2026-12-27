# VedicConnect Pilot v0.2 — deployment-ready starter

## What is real in this build
- Responsive mobile-first web UI.
- FastAPI backend and health endpoint.
- Live GenAI chat adapter using an OpenAI-compatible Chat Completions API.
- Server-side API key handling (the key is never sent to the browser).
- Telugu browser speech-recognition attempt where supported.

## Not yet integrated
- BHASHINI ASR/TTS: requires approved developer credentials and selected service IDs.
- Database, login, analytics, purohit directory, bookings, payments, reminders.
- Camera object detection and ceremony materials catalogue.
- A curated/cited ritual knowledge base (RAG). The system prompt deliberately avoids asserting ritual details as universal.

## Local run
Python 3.10+ recommended:
    python -m venv .venv
    source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
    pip install -r requirements.txt
    export LLM_API_KEY="your-provider-key"
    export LLM_BASE_URL="https://api.openai.com/v1"
    export LLM_MODEL="gpt-4o-mini"
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000 and http://127.0.0.1:8000/health.

## Render deployment
1. Put this folder in a GitHub repository.
2. Sign in to Render and connect GitHub.
3. Create a new Blueprint deployment and select the repository (Render reads render.yaml).
4. Add LLM_API_KEY as a secret environment variable in the Render dashboard.
5. Deploy; test /health and then the home page.

Free Render services can spin down after inactivity and are for testing, not production. Upgrade before public-scale or sensitive use.

## BHASHINI voice integration
Register at the BHASHINI Developer Portal and obtain approval/API credentials. Select the appropriate Telugu (`te`) and English (`en`) ASR/TTS service IDs from the portal. The key must be stored server-side as a secret. Wire audio upload through FastAPI; do not call BHASHINI directly from browser code.

## Security and pilot safeguards
- Do not collect sensitive personal information in this pilot.
- No payment or booking actions are implemented.
- Add rate limiting, abuse protection, logging redaction, privacy notice, retention controls and security review before inviting the public.
- Ritual-specific guidance and checklists must be validated by knowledgeable purohits and tagged by region/tradition.
