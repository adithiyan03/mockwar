# Security Threat Model — SyncFlow

## Overview
SyncFlow is a team coordination platform handling team communications, task management, and decision records. While not processing financial data, it handles team-sensitive information that requires protection.

## Assets
1. **User credentials** — Firebase Auth tokens, session cookies
2. **Team data** — Updates, tasks, decisions, digests
3. **File attachments** — Uploaded documents and images
4. **AI prompts/responses** — Gemini API interactions
5. **API keys and secrets** — Service account credentials

## Threat Analysis

### T1: Authentication Bypass
- **Risk**: High
- **Mitigation**: Firebase Admin SDK server-side token verification on every protected route; session cookies with httpOnly, secure, sameSite=Lax
- **Controls**: `@require_auth` decorator, `verify_id_token()`, `verify_session_cookie()`

### T2: Broken Access Control
- **Risk**: High
- **Mitigation**: Team membership checks on every data access; role-based access (admin/member); Firestore security rules
- **Controls**: `MembershipRepository.is_member()`, `@require_role()` decorator

### T3: Cross-Site Scripting (XSS)
- **Risk**: Medium
- **Mitigation**: Jinja2 autoescape enabled by default; explicit `|e` on user content; strict Content-Security-Policy via Flask-Talisman
- **Controls**: CSP headers, autoescape, input validation

### T4: Cross-Site Request Forgery (CSRF)
- **Risk**: Medium
- **Mitigation**: Flask-WTF CSRFProtect on all state-changing routes; HTMX includes CSRF token
- **Controls**: `CSRFProtect()`, double-submit cookie pattern

### T5: Sensitive Data Exposure
- **Risk**: Medium
- **Mitigation**: Cloud DLP scans user content for PII; secrets in Secret Manager (never in env vars or files); signed URLs for file access
- **Controls**: DLP integration, Secret Manager, signed URLs

### T6: Rate Limiting / DDoS
- **Risk**: Medium
- **Mitigation**: Flask-Limiter per-IP and per-user limits; Cloud Run auto-scaling with max_instances cap; reCAPTCHA Enterprise on signup
- **Controls**: Rate limiting, reCAPTCHA, Cloud Run limits

### T7: SQL Injection
- **Risk**: N/A
- **Rationale**: No SQL database. Firestore uses document-based queries that are not susceptible to injection. BigQuery queries use parameterized queries.

### T8: File Upload Attacks
- **Risk**: Low
- **Mitigation**: File type whitelist (images, PDFs, docs); 10MB size limit; sanitized filenames; signed URL uploads (files never touch the server directly)
- **Controls**: `validate_file_extension()`, `validate_file_size()`, `sanitize_filename()`

### T9: Dependency Vulnerabilities
- **Risk**: Low
- **Mitigation**: pip-audit in CI; Dependabot/Renovate for automated updates
- **Controls**: CI pipeline, automated scanning

## Security Headers
All responses include:
- `Strict-Transport-Security: max-age=31536000; includeSubDomains; preload`
- `X-Frame-Options: DENY`
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy: camera=(), microphone=(), geolocation=()`
- `Content-Security-Policy: [strict policy with nonces]`
