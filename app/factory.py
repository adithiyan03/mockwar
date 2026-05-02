"""Flask application factory for SyncFlow.

Creates and configures the Flask application with all extensions,
blueprints, middleware, and error handlers.
"""

from __future__ import annotations

import logging
from typing import Any

from flask import Flask

from app.config import Settings, get_settings
from app.extensions import configure_extensions
from app.middleware.auth import init_firebase
from app.middleware.error_handler import register_error_handlers


logger = logging.getLogger(__name__)


def create_app(settings_override: dict[str, Any] | None = None) -> Flask:
    """Create and configure the Flask application.

    Args:
        settings_override: Optional dictionary of settings to override
            defaults. Primarily used for testing.

    Returns:
        Configured Flask application instance.
    """
    settings = get_settings()

    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )

    _apply_config(app, settings, settings_override)
    _init_logging(app)
    _init_firebase_admin(app)
    configure_extensions(app)
    _register_blueprints(app)
    register_error_handlers(app)

    logger.info("SyncFlow application created successfully")
    return app


def _apply_config(
    app: Flask,
    settings: Settings,
    overrides: dict[str, Any] | None,
) -> None:
    """Apply configuration to the Flask app.

    Args:
        app: Flask application instance.
        settings: Application settings.
        overrides: Optional config overrides.
    """
    app.config["SECRET_KEY"] = settings.secret_key
    app.config["SESSION_COOKIE_SECURE"] = not settings.debug
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["MAX_CONTENT_LENGTH"] = settings.max_upload_size_bytes
    app.config["WTF_CSRF_ENABLED"] = settings.csrf_enabled
    app.config["SETTINGS"] = settings
    app.config["DEBUG"] = settings.debug
    app.config["TESTING"] = settings.testing

    # Firebase client SDK config (used by Jinja2 templates)
    app.config["GCP_PROJECT_ID"] = settings.gcp_project_id
    app.config["STORAGE_BUCKET"] = settings.storage_bucket
    app.config["FIREBASE_API_KEY"] = settings.firebase_api_key
    app.config["FIREBASE_AUTH_DOMAIN"] = settings.firebase_auth_domain
    app.config["FIREBASE_APP_ID"] = settings.firebase_app_id
    app.config["FIREBASE_MEASUREMENT_ID"] = settings.firebase_measurement_id

    if overrides:
        app.config.update(overrides)


def _init_logging(app: Flask) -> None:
    """Initialize structured logging.

    Args:
        app: Flask application instance.
    """
    settings: Settings = app.config["SETTINGS"]

    log_level = logging.DEBUG if settings.debug else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    if not settings.debug and settings.gcp_project_id:
        try:
            import google.cloud.logging as cloud_logging  # noqa: I001

            client = cloud_logging.Client(project=settings.gcp_project_id)
            client.setup_logging(log_level=log_level)
            logger.info("Cloud Logging initialized")
        except Exception:
            logger.warning("Cloud Logging unavailable, using standard logging")


def _init_firebase_admin(app: Flask) -> None:
    """Initialize Firebase Admin SDK for server-side auth.

    Args:
        app: Flask application instance.
    """
    settings: Settings = app.config["SETTINGS"]
    init_firebase(project_id=settings.gcp_project_id)


def _register_blueprints(app: Flask) -> None:
    """Register all Flask blueprints.

    Args:
        app: Flask application instance.
    """
    from app.api.auth_routes import auth_bp
    from app.api.dashboard_routes import dashboard_bp
    from app.api.decision_routes import decision_bp
    from app.api.digest_routes import digest_bp
    from app.api.health_routes import health_bp
    from app.api.notification_routes import notification_bp
    from app.api.page_routes import page_bp
    from app.api.search_routes import search_bp
    from app.api.task_routes import task_bp
    from app.api.team_routes import team_bp
    from app.api.update_routes import update_bp
    from app.jobs.digest_job import digest_job_bp
    from app.jobs.notify_job import notify_job_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(page_bp)
    app.register_blueprint(team_bp, url_prefix="/api/teams")
    app.register_blueprint(update_bp, url_prefix="/api/updates")
    app.register_blueprint(task_bp, url_prefix="/api/tasks")
    app.register_blueprint(decision_bp, url_prefix="/api/decisions")
    app.register_blueprint(digest_bp, url_prefix="/api/digests")
    app.register_blueprint(search_bp, url_prefix="/api/search")
    app.register_blueprint(notification_bp, url_prefix="/api/notifications")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(digest_job_bp, url_prefix="/jobs")
    app.register_blueprint(notify_job_bp, url_prefix="/jobs")

    logger.info("All blueprints registered")
