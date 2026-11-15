# AI-Powered Code Review Assistant

**Author:** Danish M

An automated code-review application that processes GitHub pull-request events and uses specialised AI review components to identify potential bugs, security concerns and performance issues. Findings are presented through pull-request comments and a web dashboard.

## Features

- Receive GitHub pull-request webhook events.
- Run bug, security and performance review agents.
- Execute review tasks concurrently.
- Route requests through configured primary and fallback AI providers.
- Store review results in a database.
- Display review history and summary statistics in a web interface.
- Integrate with GitHub through its REST API.

AI-generated findings are suggestions and require human verification before changes are merged.

## Architecture

| Component | Responsibility |
|---|---|
| FastAPI backend | HTTP endpoints and webhook handling |
| Review orchestrator | Coordinates specialised review agents |
| Bug agent | Identifies potential correctness issues |
| Security agent | Flags possible security weaknesses |
| Performance agent | Highlights potential efficiency concerns |
| AI provider services | Communicate with configured model providers |
| GitHub service | Retrieves pull-request data and posts comments |
| SQLAlchemy | Database access |
| React frontend | Review dashboard and result presentation |

## Technology stack

- Python 3.11
- FastAPI and Uvicorn
- React 18, Vite and Tailwind CSS
- SQLAlchemy and SQLite
- Docker and Docker Compose
- Configurable Gemini and Groq integrations

## Prerequisites

- Python 3.11
- Node.js and npm
- Docker and Docker Compose (optional)
- A GitHub token with the permissions required by the configured webhook workflow
- API credentials for at least one supported AI provider

## Local setup

### Backend

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
pip install -r requirements.txt
```

Configure the environment variables described below, then start the API:

```bash
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The frontend development server uses the port configured by Vite. The current project configuration documents port 5173.

### Docker

From the repository root:

```bash
docker compose up --build
```

## Environment configuration

Create a local `.env` file from the supplied example file, if present. Configure:

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Credential for the Gemini provider |
| `GROQ_API_KEY` | Credential for the Groq provider |
| `GITHUB_TOKEN` | GitHub API access |
| `GITHUB_WEBHOOK_SECRET` | Verifies incoming webhook requests |
| `DATABASE_URL` | Database connection string |
| `FRONTEND_URL` | Allowed frontend origin |
| `PRIMARY_AI` | Primary provider selection |
| `FALLBACK_AI` | Fallback provider selection |

Never commit API keys, personal access tokens or webhook secrets.

## GitHub webhook configuration

1. Expose the backend through a trusted HTTPS endpoint.
2. Register the endpoint ending in `/webhook` in the target repository's webhook settings.
3. Select JSON as the payload content type.
4. Configure the same secret in GitHub and the backend environment.
5. Enable the pull-request event required by the application.
6. Open a test pull request and inspect the webhook delivery and review logs.

## Limitations and security

- AI findings can be incomplete, incorrect or overly broad.
- Review comments should be validated by a developer.
- Restrict webhook access and validate signatures before deployment.
- Apply least-privilege permissions to GitHub tokens.
- Configure CORS and database access for the deployment environment.
- Do not submit private source code to an AI provider unless the repository owner has approved that data flow.

## Author

Danish M
