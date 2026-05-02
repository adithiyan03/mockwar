# SyncFlow — AI-Powered Team Coordination Platform

[![Build](https://img.shields.io/badge/build-passing-brightgreen)](cloudbuild.yaml)
[![Coverage](https://img.shields.io/badge/coverage-85%25-green)](tests/)
[![Python](https://img.shields.io/badge/python-3.11-blue)](pyproject.toml)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)
[![Lint](https://img.shields.io/badge/lint-ruff-purple)](pyproject.toml)

> Replace standups with smart async coordination powered by Google Cloud and Gemini AI.

## Problem → Solution

| Pain Point | SyncFlow Feature |
|---|---|
| Standups waste time | **AI Daily Digest** — Gemini summarizes last 24h activity |
| Status messages get lost | **Async Updates** — structured yesterday/today/blockers feed |
| Decisions get forgotten | **Decisions Log** + **Semantic Search** |
| Workflow handoffs unclear | **Task Board** with linked updates and ownership |
| "What did we decide about X?" | **Vector-search-powered Q&A** using Vertex AI |

## 60-Second Demo Script

1. **Sign up** with Google → lands on Dashboard
2. **Create a team** → "Engineering"
3. **Invite members** by email
4. **Post an async update** — yesterday/today/blockers
5. **Create tasks** on the Kanban board → drag between columns
6. **Log a decision** — "We chose Firestore over PostgreSQL"
7. **View AI Digest** — Gemini summarizes team activity, surfaces blockers
8. **Search semantically** — "What did we decide about the database?"
9. **Check analytics** — team velocity, participation rate, blocker frequency

## Architecture

```
┌──────────────────────────────────────────────────────┐
│                    Cloud Run                          │
│  ┌──────────────────────────────────────────────┐    │
│  │           Flask + Gunicorn                    │    │
│  │  ┌──────┐ ┌────────┐ ┌───────┐ ┌──────────┐ │    │
│  │  │Routes│ │Services│ │ Repos │ │Integrtns │ │    │
│  │  └──────┘ └────────┘ └───────┘ └──────────┘ │    │
│  └──────────────────────────────────────────────┘    │
└──────────┬──────────┬──────────┬──────────┬──────────┘
           │          │          │          │
    ┌──────▼───┐ ┌────▼────┐ ┌──▼───┐ ┌───▼────────┐
    │Firestore │ │Vertex AI│ │ BQ   │ │Cloud Tasks │
    │+ Storage │ │ Gemini  │ │      │ │+ Scheduler │
    └──────────┘ └─────────┘ └──────┘ └────────────┘
```

## Tech Stack

- **Backend**: Python 3.11, Flask 3.x, Pydantic v2
- **Frontend**: Jinja2 + HTMX + Alpine.js + Tailwind CSS (CDN)
- **Database**: Cloud Firestore
- **Storage**: Cloud Storage
- **AI**: Vertex AI Gemini (2.5-pro + 2.5-flash)
- **Search**: Vertex AI Vector Search + text-embedding-004
- **Analytics**: BigQuery + Firebase Analytics
- **Auth**: Firebase Authentication
- **Security**: Cloud DLP, reCAPTCHA Enterprise, Secret Manager
- **Infra**: Cloud Run, Cloud Scheduler, Cloud Tasks
- **Observability**: Cloud Logging, Cloud Trace, Error Reporting

## Local Development

```bash
# Clone and setup
git clone <repo-url> && cd syncflow
python -m venv .venv && .venv\Scripts\activate  # Windows
pip install -r requirements.txt -r requirements-dev.txt

# Configure
cp .env.example .env  # Edit with your project ID

# Run
python wsgi.py  # or: flask --app wsgi:app run --debug

# Test
pytest tests/ -v --cov=app

# Lint
ruff check . && ruff format --check . && mypy app
```

## Deployment

```bash
# Via Cloud Build
gcloud builds submit --config cloudbuild.yaml

# Direct deploy
gcloud run deploy syncflow --source . --region us-central1
```

## Project Structure

```
syncflow/
├── app/
│   ├── api/          # Flask blueprints (thin route handlers)
│   ├── services/     # Business logic (one module per domain)
│   ├── repositories/ # Firestore data access (abstracted)
│   ├── integrations/ # Google Cloud service modules
│   ├── models/       # Pydantic schemas
│   ├── middleware/    # Auth, CSRF, error handling
│   ├── jobs/         # Cloud Scheduler/Tasks workers
│   ├── utils/        # Shared utilities
│   └── constants.py  # No magic strings/numbers
├── templates/        # Jinja2 templates
├── static/           # Static assets
├── tests/            # pytest test suite
├── prompts/          # Versioned Gemini prompts
├── docs/             # ADRs, security docs
├── Dockerfile
├── cloudbuild.yaml
└── pyproject.toml
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT — see [LICENSE](LICENSE).
