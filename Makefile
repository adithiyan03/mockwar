.PHONY: dev test lint format typecheck security deploy clean

# Development
dev:
	python wsgi.py

# Testing
test:
	pytest tests/ -v --cov=app --cov-report=term --cov-report=xml

test-unit:
	pytest tests/unit/ -v --cov=app

# Linting & Formatting
lint:
	ruff check .
	ruff format --check .

format:
	ruff check --fix .
	ruff format .

typecheck:
	mypy app --strict --ignore-missing-imports

# Security
security:
	bandit -r app -c pyproject.toml
	pip-audit -r requirements.txt

# All checks
check: lint typecheck test security

# Deployment
deploy:
	gcloud builds submit --config cloudbuild.yaml

# Clean
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .ruff_cache -exec rm -rf {} + 2>/dev/null || true
	rm -f coverage.xml .coverage
