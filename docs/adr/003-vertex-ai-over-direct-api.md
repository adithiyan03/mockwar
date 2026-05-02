# ADR-003: Vertex AI SDK Over Direct Gemini REST API

## Status
Accepted

## Context
We need to integrate Gemini AI for digest generation and suggestions. Options:
1. Direct REST API calls to the Gemini API
2. Vertex AI SDK (google-cloud-aiplatform)

## Decision
We chose **Vertex AI SDK**.

## Rationale
- **Managed authentication** — Uses Application Default Credentials, no API key management
- **Enterprise features** — VPC-SC support, audit logging, IAM-based access control
- **Consistent SDK** — Same Python SDK for Gemini, Embeddings, and Vector Search
- **Model versioning** — Pin to specific model versions in code
- **Structured output** — Built-in JSON response mode
- **Streaming support** — Native streaming for real-time suggestions
- **Cost tracking** — Per-project billing with labels

## Consequences
- Slightly more setup than a simple API key
- Requires GCP project with Vertex AI API enabled
- SDK is heavier than raw HTTP requests
