# ADR-001: Flask + HTMX Over a Node SPA

## Status
Accepted

## Context
We need to choose a frontend architecture for SyncFlow. Options:
1. React/Vue SPA with Node.js build toolchain
2. Flask + Jinja2 server-rendered with HTMX for interactivity

## Decision
We chose **Flask + Jinja2 + HTMX + Alpine.js**.

## Rationale
- **No Node toolchain** — Python-only stack simplifies deployment and CI
- **Faster first paint** — Server-rendered HTML loads instantly, no JS bundle to download
- **HTMX** — Provides SPA-like interactivity (partial updates, no full page reloads) with zero client-side framework overhead
- **Alpine.js** — Lightweight reactivity for forms and modals where HTMX isn't sufficient
- **Tailwind via CDN** — No PostCSS build step needed
- **SEO-friendly** — Server-rendered content is indexable by default
- **Simpler mental model** — Backend developers can build the full stack without learning React

## Consequences
- Limited client-side interactivity compared to a full SPA
- HTMX patterns may be unfamiliar to developers used to React
- No offline support (acceptable for a team coordination tool)
