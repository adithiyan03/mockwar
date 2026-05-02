# ADR-002: Firestore Over PostgreSQL

## Status
Accepted

## Context
We need a primary database for SyncFlow. Options:
1. Cloud SQL (PostgreSQL)
2. Cloud Firestore

## Decision
We chose **Cloud Firestore**.

## Rationale
- **Serverless** — No instance management, auto-scaling, zero-maintenance
- **Document model** — Maps naturally to our domain (teams, updates, tasks are nested documents)
- **Real-time listeners** — Future capability for live updates
- **Deep GCP integration** — Security rules, Firebase Auth integration, automatic backups
- **Cost-effective** — Pay per operation; free tier generous for low traffic
- **Offline support** — Built-in for mobile clients (future feature)
- **No ORM needed** — Python SDK is clean and well-documented

## Consequences
- No SQL joins — must denormalize or make multiple queries
- Limited transaction support compared to PostgreSQL
- Composite indexes must be explicitly defined
- No arbitrary text search (mitigated by Vertex AI Vector Search)
