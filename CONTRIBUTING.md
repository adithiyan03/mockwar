# Contributing to SyncFlow

## Development Setup

1. Clone the repository
2. Create a virtual environment: `python -m venv .venv`
3. Activate: `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (Unix)
4. Install dependencies: `pip install -r requirements.txt -r requirements-dev.txt`
5. Copy `.env.example` to `.env` and configure
6. Run the app: `python wsgi.py`

## Code Standards

- **Python 3.11** with type hints on all functions
- **ruff** for linting and formatting
- **mypy --strict** for type checking
- **Google-style docstrings** on all public functions
- **Pydantic v2** for all data validation
- No file > 300 lines, no function > 50 lines

## Git Workflow

- Use [Conventional Commits](https://www.conventionalcommits.org/):
  - `feat:` for new features
  - `fix:` for bug fixes
  - `docs:` for documentation
  - `test:` for test additions
  - `refactor:` for code restructuring
  - `chore:` for maintenance

## Testing

- Write unit tests for all services, repositories, and utilities
- Target >85% line coverage
- Run tests: `pytest tests/ -v --cov=app`

## Pre-commit Hooks

Install pre-commit hooks:
```bash
pre-commit install
```

This runs ruff, mypy, and bandit on every commit.

## Code of Conduct

See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
