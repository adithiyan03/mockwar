# Google Services Integration

## Architecture Diagram

```mermaid
graph TB
    Client["Browser Client"]
    CDN["Firebase JS SDK + gtag.js"]
    CloudRun["Cloud Run (Flask)"]

    Client -->|HTTPS| CloudRun
    Client -->|Auth| CDN

    subgraph Auth["Authentication"]
        FirebaseAuth["Firebase Auth"]
        AdminSDK["Firebase Admin SDK"]
    end

    subgraph Storage["Data Storage"]
        Firestore["Cloud Firestore"]
        GCS["Cloud Storage"]
    end

    subgraph AI["Vertex AI"]
        GeminiPro["Gemini 2.5 Pro"]
        GeminiFlash["Gemini 2.5 Flash"]
        Embeddings["text-embedding-004"]
        VectorSearch["Vector Search"]
    end

    subgraph Analytics["Analytics"]
        BigQuery["BigQuery"]
        FirebaseAnalytics["Firebase Analytics"]
    end

    subgraph Jobs["Async Processing"]
        Scheduler["Cloud Scheduler"]
        Tasks["Cloud Tasks"]
    end

    subgraph Security["Security"]
        SecretMgr["Secret Manager"]
        DLP["Cloud DLP"]
        reCAPTCHA["reCAPTCHA Enterprise"]
    end

    subgraph Observability["Observability"]
        Logging["Cloud Logging"]
        Trace["Cloud Trace"]
        ErrorRpt["Error Reporting"]
    end

    CDN -->|ID Token| CloudRun
    CloudRun -->|verify_id_token| AdminSDK
    AdminSDK --> FirebaseAuth

    CloudRun --> Firestore
    CloudRun --> GCS
    CloudRun -->|Digest| GeminiPro
    CloudRun -->|Suggestions| GeminiFlash
    CloudRun -->|Embed| Embeddings
    CloudRun -->|Search| VectorSearch
    CloudRun --> BigQuery
    CloudRun --> SecretMgr
    CloudRun --> DLP
    CloudRun --> reCAPTCHA

    Scheduler -->|OIDC| CloudRun
    Tasks -->|OIDC| CloudRun

    CloudRun --> Logging
    CloudRun --> Trace
    CloudRun --> ErrorRpt

    Client --> FirebaseAnalytics
    FirebaseAnalytics --> BigQuery
```

## Service Details

### 1. Firebase Authentication
- **Files**: `app/middleware/auth.py`, `app/api/auth_routes.py`, `templates/login.html`
- **User Value**: Secure sign-in via Google or email/password
- **Why**: Industry-standard auth with built-in Google Sign-In, session cookies, and custom claims for role-based access
- **Setup**: Enable in Firebase Console → Authentication → Sign-in method

### 2. Cloud Firestore
- **Files**: `app/repositories/*.py`
- **User Value**: Real-time, scalable database for all team data
- **Why**: Schemaless document model maps naturally to our domain (teams, updates, tasks, decisions); auto-scaling; offline support
- **Collections**: users, teams, memberships, updates, tasks, decisions, digests, notifications, embeddings

### 3. Cloud Storage
- **Files**: `app/integrations/storage.py`
- **User Value**: File attachments on updates (images, PDFs, docs)
- **Why**: Signed URLs for secure upload/download; lifecycle rules; CDN integration

### 4. Vertex AI Gemini (gemini-2.5-pro)
- **Files**: `app/integrations/gemini.py`, `app/services/digest_service.py`, `prompts/digest.txt`
- **User Value**: AI daily digests that replace standups
- **Why**: Most capable model for nuanced team activity summarization; structured JSON output; temperature 0.3 for consistency

### 5. Vertex AI Gemini (gemini-2.5-flash)
- **Files**: `app/integrations/gemini.py`, `prompts/suggestions.txt`
- **User Value**: Real-time task suggestions while typing updates
- **Why**: Fast inference for inline suggestions; lower cost for high-frequency calls

### 6. Vertex AI Embeddings (text-embedding-004)
- **Files**: `app/integrations/vector_search.py`, `app/services/update_service.py`
- **User Value**: Powers semantic search — "what did we decide about pricing?"
- **Why**: 768-dim embeddings optimized for text similarity; supports the core "Q&A over decisions" feature

### 7. Vertex AI Vector Search
- **Files**: `app/integrations/vector_search.py`, `app/api/search_routes.py`
- **User Value**: Sub-second semantic search over all team content
- **Why**: Managed vector database with ANN algorithms; scales to millions of embeddings

### 8. BigQuery
- **Files**: `app/integrations/bigquery.py`, `app/api/dashboard_routes.py`
- **User Value**: Analytics dashboard — velocity, participation, blockers
- **Why**: Best-in-class analytics warehouse; SQL interface for complex aggregations; partitioning by date for cost control

### 9. Cloud Run
- **Files**: `Dockerfile`, `cloudbuild.yaml`
- **User Value**: Hosts the entire application
- **Why**: Serverless containers; auto-scaling; min_instances=0 for cost

### 10. Cloud Scheduler
- **Files**: `app/jobs/digest_job.py`
- **User Value**: Daily digest generation at team-configured time
- **Why**: Managed cron; OIDC auth for secure invocation

### 11. Cloud Tasks
- **Files**: `app/jobs/notify_job.py`
- **User Value**: Reliable notification delivery
- **Why**: At-least-once delivery; rate limiting; retries with backoff

### 12. Secret Manager
- **Files**: `app/config.py`
- **User Value**: Secure credential management
- **Why**: Version-controlled secrets; IAM-based access; rotation support

### 13. Cloud DLP
- **Files**: `app/integrations/dlp.py`, `app/services/update_service.py`
- **User Value**: PII detection/redaction in user content
- **Why**: Protects sensitive data before storage or AI processing; configurable per team

### 14. reCAPTCHA Enterprise
- **Files**: `app/integrations/recaptcha.py`
- **User Value**: Bot protection on signup and invite
- **Why**: Score-based assessment; no user friction; enterprise-grade protection

### 15. Cloud Logging
- **Files**: `app/factory.py`
- **User Value**: Structured application logs for debugging
- **Why**: Integrated with Cloud Run; JSON structured logging; log-based alerting

### 16. Cloud Trace
- **Files**: `app/factory.py`
- **User Value**: Request tracing across services
- **Why**: OpenTelemetry integration; latency analysis; dependency mapping

### 17. Error Reporting
- **Files**: `app/factory.py`
- **User Value**: Automatic error aggregation and alerting
- **Why**: Groups errors by stack trace; integrates with Cloud Logging

### 18. Firebase Analytics
- **Files**: `templates/base.html` (gtag.js)
- **User Value**: User behavior insights
- **Why**: Client-side event tracking; automatic BigQuery export

## Cost Estimate

| Traffic Level | Monthly Cost | Notes |
|---|---|---|
| Low (100 users) | ~$5-15 | Free tier covers most services |
| Medium (1K users) | ~$50-100 | Vertex AI is the primary cost driver |
| High (10K users) | ~$200-500 | Consider reserved capacity for Vertex AI |
