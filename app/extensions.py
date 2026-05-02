"""Flask extension initialization.

Configures Flask-WTF CSRF protection, Flask-Talisman security headers,
and Flask-Limiter rate limiting.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman
from flask_wtf.csrf import CSRFProtect

if TYPE_CHECKING:
    from flask import Flask

logger = logging.getLogger(__name__)

csrf = CSRFProtect()
talisman = Talisman()
limiter = Limiter(key_func=get_remote_address)


def configure_extensions(app: Flask) -> None:
    """Initialize all Flask extensions.

    Args:
        app: Flask application instance.
    """
    _configure_csrf(app)
    _configure_talisman(app)
    _configure_limiter(app)
    logger.info("Extensions configured")


def _configure_csrf(app: Flask) -> None:
    """Configure CSRF protection.

    Args:
        app: Flask application instance.
    """
    csrf.init_app(app)
    # Exempt API routes that use Bearer token auth
    csrf.exempt("app.api.health_routes.health_bp")
    csrf.exempt("app.jobs.digest_job.digest_job_bp")
    csrf.exempt("app.jobs.notify_job.notify_job_bp")


def _configure_talisman(app: Flask) -> None:
    """Configure security headers via Flask-Talisman.

    Args:
        app: Flask application instance.
    """
    csp = {
        "default-src": "'self'",
        "script-src": [
            "'self'",
            "'unsafe-inline'",
            "'unsafe-eval'",
            "https://unpkg.com",
            "https://cdn.jsdelivr.net",
            "https://cdn.tailwindcss.com",
            "https://www.gstatic.com",
            "https://www.googletagmanager.com",
            "https://apis.google.com",
        ],
        "style-src": [
            "'self'",
            "'unsafe-inline'",
            "https://cdn.tailwindcss.com",
            "https://fonts.googleapis.com",
        ],
        "font-src": [
            "'self'",
            "https://fonts.gstatic.com",
        ],
        "img-src": [
            "'self'",
            "data:",
            "https://storage.googleapis.com",
            "https://lh3.googleusercontent.com",
            "https://*.googleusercontent.com",
        ],
        "connect-src": [
            "'self'",
            "https://identitytoolkit.googleapis.com",
            "https://securetoken.googleapis.com",
            "https://www.googleapis.com",
            "https://firebaseinstallations.googleapis.com",
            "https://www.google-analytics.com",
            "https://firebase.googleapis.com",
            "https://firebaselogging-pa.googleapis.com",
        ],
        "frame-src": [
            "'self'",
            "https://accounts.google.com",
            "https://www.google.com",
            "https://prompt-wars1.firebaseapp.com",
            "https://*.firebaseapp.com",
        ],
    }

    talisman.init_app(
        app,
        content_security_policy=csp,
        force_https=not app.config.get("DEBUG", False),
        strict_transport_security=True,
        strict_transport_security_max_age=31536000,
        strict_transport_security_include_subdomains=True,
        strict_transport_security_preload=True,
        frame_options="SAMEORIGIN",
        referrer_policy="strict-origin-when-cross-origin",
    )


def _configure_limiter(app: Flask) -> None:
    """Configure rate limiting.

    Args:
        app: Flask application instance.
    """
    from app.config import Settings

    settings: Settings = app.config["SETTINGS"]
    app.config["RATELIMIT_DEFAULT"] = settings.rate_limit_default

    limiter.init_app(app)
