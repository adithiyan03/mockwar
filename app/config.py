"""Application configuration using Pydantic settings.

All configuration is loaded from environment variables with sensible
defaults. Secrets are loaded from Google Cloud Secret Manager in
production environments.
"""

from __future__ import annotations

import os
from functools import lru_cache

from pydantic import BaseModel, Field


class Settings(BaseModel):
    """Application settings loaded from environment variables.

    Attributes:
        gcp_project_id: Google Cloud project ID.
        gcp_region: Google Cloud region.
        debug: Enable debug mode.
        testing: Enable testing mode.
        secret_key: Flask secret key for sessions.
        csrf_enabled: Enable CSRF protection.
        max_upload_size_bytes: Maximum file upload size.
        firestore_emulator_host: Firestore emulator host for local dev.
        storage_bucket: Cloud Storage bucket name.
        bigquery_dataset: BigQuery dataset name.
        vertex_ai_location: Vertex AI location.
        digest_model: Gemini model for digests.
        suggestion_model: Gemini model for inline suggestions.
        embedding_model: Embedding model name.
        vector_search_index_endpoint: Vector Search index endpoint.
        vector_search_deployed_index_id: Deployed index ID.
        recaptcha_site_key: reCAPTCHA site key.
        recaptcha_score_threshold: Minimum reCAPTCHA score.
        rate_limit_default: Default rate limit.
        rate_limit_auth: Rate limit for auth endpoints.
        cloud_run_service_url: Cloud Run service URL.
        sendgrid_api_key_secret: Secret Manager name for SendGrid key.
        notification_sender_email: Email sender address.
        dlp_enabled: Enable Cloud DLP scanning.
        min_instances: Cloud Run minimum instances.
        max_instances: Cloud Run maximum instances.
    """

    gcp_project_id: str = Field(default="")
    gcp_region: str = Field(default="us-central1")
    debug: bool = Field(default=False)
    testing: bool = Field(default=False)
    secret_key: str = Field(default="dev-secret-key-change-in-production")
    csrf_enabled: bool = Field(default=True)
    max_upload_size_bytes: int = Field(default=10 * 1024 * 1024)  # 10MB

    # Firestore
    firestore_emulator_host: str = Field(default="")

    # Cloud Storage
    storage_bucket: str = Field(default="")

    # BigQuery
    bigquery_dataset: str = Field(default="syncflow_analytics")

    # Vertex AI
    vertex_ai_location: str = Field(default="us-central1")
    digest_model: str = Field(default="gemini-2.5-pro")
    suggestion_model: str = Field(default="gemini-2.5-flash")
    embedding_model: str = Field(default="text-embedding-004")
    vector_search_index_endpoint: str = Field(default="")
    vector_search_deployed_index_id: str = Field(default="")

    # reCAPTCHA
    recaptcha_site_key: str = Field(default="")
    recaptcha_score_threshold: float = Field(default=0.5)

    # Rate Limiting
    rate_limit_default: str = Field(default="200/hour")
    rate_limit_auth: str = Field(default="10/minute")

    # Cloud Run
    cloud_run_service_url: str = Field(default="http://localhost:8080")
    min_instances: int = Field(default=0)
    max_instances: int = Field(default=10)

    # Notifications
    sendgrid_api_key_secret: str = Field(default="sendgrid-api-key")
    notification_sender_email: str = Field(default="noreply@syncflow.app")

    # DLP
    dlp_enabled: bool = Field(default=True)

    # Firebase Client SDK (for frontend)
    firebase_api_key: str = Field(default="")
    firebase_auth_domain: str = Field(default="")
    firebase_app_id: str = Field(default="")
    firebase_measurement_id: str = Field(default="")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and cache application settings from environment variables.

    Returns:
        Cached Settings instance.
    """
    return Settings(
        gcp_project_id=os.getenv("GCP_PROJECT_ID", ""),
        gcp_region=os.getenv("GCP_REGION", "us-central1"),
        debug=os.getenv("DEBUG", "false").lower() == "true",
        testing=os.getenv("TESTING", "false").lower() == "true",
        secret_key=os.getenv("SECRET_KEY", "dev-secret-key-change-in-production"),
        csrf_enabled=os.getenv("CSRF_ENABLED", "true").lower() == "true",
        firestore_emulator_host=os.getenv("FIRESTORE_EMULATOR_HOST", ""),
        storage_bucket=os.getenv("STORAGE_BUCKET", ""),
        bigquery_dataset=os.getenv("BIGQUERY_DATASET", "syncflow_analytics"),
        vertex_ai_location=os.getenv("VERTEX_AI_LOCATION", "us-central1"),
        digest_model=os.getenv("DIGEST_MODEL", "gemini-2.5-pro"),
        suggestion_model=os.getenv("SUGGESTION_MODEL", "gemini-2.5-flash"),
        embedding_model=os.getenv("EMBEDDING_MODEL", "text-embedding-004"),
        vector_search_index_endpoint=os.getenv("VECTOR_SEARCH_INDEX_ENDPOINT", ""),
        vector_search_deployed_index_id=os.getenv("VECTOR_SEARCH_DEPLOYED_INDEX_ID", ""),
        recaptcha_site_key=os.getenv("RECAPTCHA_SITE_KEY", ""),
        recaptcha_score_threshold=float(os.getenv("RECAPTCHA_SCORE_THRESHOLD", "0.5")),
        rate_limit_default=os.getenv("RATE_LIMIT_DEFAULT", "200/hour"),
        rate_limit_auth=os.getenv("RATE_LIMIT_AUTH", "10/minute"),
        cloud_run_service_url=os.getenv("CLOUD_RUN_SERVICE_URL", "http://localhost:8080"),
        sendgrid_api_key_secret=os.getenv("SENDGRID_API_KEY_SECRET", "sendgrid-api-key"),
        notification_sender_email=os.getenv("NOTIFICATION_SENDER_EMAIL", "noreply@syncflow.app"),
        dlp_enabled=os.getenv("DLP_ENABLED", "true").lower() == "true",
        firebase_api_key=os.getenv("FIREBASE_API_KEY", ""),
        firebase_auth_domain=os.getenv("FIREBASE_AUTH_DOMAIN", ""),
        firebase_app_id=os.getenv("FIREBASE_APP_ID", ""),
        firebase_measurement_id=os.getenv("FIREBASE_MEASUREMENT_ID", ""),
    )
