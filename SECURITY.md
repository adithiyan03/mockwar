# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.0.x   | ✅        |

## Reporting a Vulnerability

If you discover a security vulnerability in SyncFlow, please report it responsibly:

1. **Do NOT** open a public GitHub issue
2. Email security@syncflow.app with:
   - Description of the vulnerability
   - Steps to reproduce
   - Impact assessment
   - Suggested fix (if any)

We will acknowledge receipt within 48 hours and provide a detailed response within 7 days.

## Security Measures

### Authentication
- Firebase Authentication with server-side ID token verification
- Session cookies: httpOnly, secure, sameSite=Lax
- Role-based access control via Firebase custom claims

### Data Protection
- All secrets stored in Google Cloud Secret Manager
- Cloud DLP scans user content for PII before storage
- Pydantic validation on every request body
- Output encoding via Jinja2 autoescape

### Transport Security
- HTTPS enforced via Flask-Talisman
- HSTS with preload (max-age=31536000)
- Strict Content-Security-Policy

### Infrastructure
- Cloud Run with invoker-restricted endpoints
- OIDC auth for Cloud Scheduler and Cloud Tasks
- Rate limiting on auth and AI endpoints
- reCAPTCHA Enterprise on signup and invite

### Code Quality
- bandit security linting (zero high/medium issues)
- pip-audit dependency vulnerability scanning
- gitleaks for secrets detection
- Conventional Commits for audit trail

## Threat Model

See [docs/security.md](docs/security.md) for the full threat model analysis.
