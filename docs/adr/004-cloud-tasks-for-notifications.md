# ADR-004: Cloud Tasks for Notification Fanout

## Status
Accepted

## Context
When a user posts an update or is mentioned, we need to notify all relevant team members. Options:
1. Synchronous notification in the request handler
2. Background thread/process
3. Cloud Tasks queue

## Decision
We chose **Cloud Tasks** for notification fanout.

## Rationale
- **Reliability** — At-least-once delivery with automatic retries and exponential backoff
- **Decoupled** — Update posting is fast; notification delivery is async
- **Rate limiting** — Cloud Tasks provides built-in rate limiting to avoid overwhelming the notification service
- **Observability** — Task execution is logged in Cloud Logging
- **OIDC auth** — Worker endpoints are secured with service account authentication
- **Scalable** — Handles thousands of notifications without blocking user requests
- **Cost-effective** — Pay per task; generous free tier

## Consequences
- Slight delay in notification delivery (acceptable for async coordination)
- Requires Cloud Tasks API enabled and queue configuration
- Worker endpoint must be idempotent (Cloud Tasks may retry)
