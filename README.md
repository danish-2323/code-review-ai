# AI-Powered Code Review Assistant

Automatically reviews every GitHub Pull Request using 3 parallel AI agents (Bug, Security, Performance) and posts inline comments directly to the PR.

## Tech Stack

| Layer      | Tech                                      |
|------------|-------------------------------------------|
| Backend    | Python 3.11 · FastAPI · Uvicorn           |
| Frontend   | React 18 · Tailwind CSS · Vite            |
| Primary AI | Google Gemini 2.5 Flash (FREE)            |
| Fallback AI| Groq llama-3.3-70b-versatile (FREE)       |
| Database   | SQLite via SQLAlchemy                     |
| Deployment | Docker + docker-compose                   |
| Tunnel     | ngrok (free tier)                         |

## Quick Start

### 1. Get Free API Keys

| Service | URL | Free Tier |
|---------|-----|-----------|
| Gemini  | https://aistudio.google.com | 1500 req/day |
| Groq    | https://console.groq.com | 14,400 req/day |
| GitHub  | Settings → Developer settings → PAT | Free |

### 2. Configure

```bash
cp .env.example .env
# Edit .env and fill in all 4 API keys
```

### 3. Run with Docker

```bash
docker-compose up --build
```

### 4. Expose webhook with ngrok

```bash
ngrok http 8000
# Copy the https URL, e.g. https://abc123.ngrok.io
```

### 5. Add GitHub Webhook

Go to your repo → Settings → Webhooks → Add webhook:
- **Payload URL**: `https://abc123.ngrok.io/webhook`
- **Content type**: `application/json`
- **Secret**: same value as `GITHUB_WEBHOOK_SECRET` in .env
- **Events**: Pull requests only

### 6. Open the Dashboard

Visit http://localhost:5173

Open a Pull Request on your repo — the review will start automatically!

## Project Structure

```
ai-code-reviewer/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Settings & env validation
│   ├── database.py          # SQLAlchemy engine & session
│   ├── models.py            # ORM models + Pydantic schemas
│   ├── agents/
│   │   ├── orchestrator.py  # Runs 3 agents in parallel
│   │   ├── bug_agent.py     # Detects bugs
│   │   ├── security_agent.py# Detects security issues
│   │   └── performance_agent.py # Detects perf issues
│   ├── services/
│   │   ├── gemini_service.py# Gemini AI calls + retry
│   │   ├── groq_service.py  # Groq AI calls + retry
│   │   ├── ai_router.py     # Primary/fallback routing
│   │   └── github_service.py# GitHub REST API calls
│   └── routes/
│       ├── webhook.py       # POST /webhook
│       └── dashboard.py     # GET /api/reviews, /api/stats
└── frontend/
    └── src/
        ├── App.jsx
        ├── components/      # Dashboard, cards, filters…
        └── api/client.js    # Axios API client
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `GEMINI_API_KEY` | From aistudio.google.com |
| `GROQ_API_KEY` | From console.groq.com |
| `GITHUB_TOKEN` | GitHub Personal Access Token (repo scope) |
| `GITHUB_WEBHOOK_SECRET` | Any random string (must match webhook config) |
| `DATABASE_URL` | SQLite path (default: `sqlite:///./reviews.db`) |
| `FRONTEND_URL` | Frontend origin for CORS (default: `http://localhost:5173`) |
| `PORT` | Backend port (default: `8000`) |
| `PRIMARY_AI` | `gemini` or `groq` |
| `FALLBACK_AI` | `groq` or `gemini` |
