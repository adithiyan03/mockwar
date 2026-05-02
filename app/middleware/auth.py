"""Firebase Authentication middleware.

Provides decorators for protecting Flask routes with Firebase Auth
verification. Supports both session cookies and Bearer tokens.
"""

from __future__ import annotations

import functools
import logging
from typing import Any, ParamSpec, TypeVar

import firebase_admin
from firebase_admin import auth as firebase_auth
from flask import g, redirect, request, url_for

from app.constants import TeamRole

logger = logging.getLogger(__name__)

P = ParamSpec("P")
T = TypeVar("T")

_firebase_app: firebase_admin.App | None = None


def init_firebase(project_id: str = "") -> None:
    """Initialize Firebase Admin SDK.

    Args:
        project_id: GCP project ID. If empty, uses default credentials.
    """
    global _firebase_app  # noqa: PLW0603
    if _firebase_app is not None:
        return

    try:
        options: dict[str, str] = {}
        if project_id:
            options["projectId"] = project_id

        cred = firebase_admin.credentials.ApplicationDefault()
        _firebase_app = firebase_admin.initialize_app(cred, options=options)
        logger.info("Firebase Admin SDK initialized")
    except Exception:
        logger.warning("Firebase Admin SDK initialization failed — using mock auth")


def verify_token(id_token: str) -> dict[str, Any] | None:
    """Verify a Firebase ID token.

    Args:
        id_token: The Firebase ID token to verify.

    Returns:
        Decoded token claims if valid, None otherwise.
    """
    try:
        decoded = firebase_auth.verify_id_token(id_token)
        return dict(decoded)
    except Exception:
        logger.warning("Token verification failed")
        return None


def verify_session_cookie(session_cookie: str) -> dict[str, Any] | None:
    """Verify a Firebase session cookie.

    Args:
        session_cookie: The Firebase session cookie to verify.

    Returns:
        Decoded token claims if valid, None otherwise.
    """
    try:
        decoded = firebase_auth.verify_session_cookie(
            session_cookie, check_revoked=True
        )
        return dict(decoded)
    except Exception:
        logger.warning("Session cookie verification failed")
        return None


def create_session_cookie(id_token: str, expires_in_seconds: int = 432000) -> str | None:
    """Create a Firebase session cookie from an ID token.

    Args:
        id_token: Firebase ID token.
        expires_in_seconds: Cookie expiry in seconds (default 5 days).

    Returns:
        Session cookie string if successful, None otherwise.
    """
    try:
        from datetime import timedelta

        expires_in = timedelta(seconds=expires_in_seconds)
        cookie: str = firebase_auth.create_session_cookie(id_token, expires_in=expires_in)
        return cookie
    except Exception:
        logger.exception("Failed to create session cookie")
        return None


def get_current_user() -> dict[str, Any] | None:
    """Extract and verify the current user from the request.

    Checks session cookie first, then Authorization Bearer header.

    Returns:
        Decoded user claims if authenticated, None otherwise.
    """
    # Check session cookie
    session_cookie = request.cookies.get("session")
    if session_cookie:
        claims = verify_session_cookie(session_cookie)
        if claims:
            return claims

    # Check Authorization header
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        claims = verify_token(token)
        if claims:
            return claims

    return None


def require_auth(f: Any) -> Any:
    """Decorator to require Firebase authentication on a route.

    Sets g.user with the decoded token claims.

    Args:
        f: The route function to protect.

    Returns:
        Wrapped function that checks authentication.
    """
    @functools.wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        """Check authentication before executing route.

        Args:
            *args: Positional arguments.
            **kwargs: Keyword arguments.

        Returns:
            Route response or redirect to login.
        """
        user = get_current_user()
        if user is None:
            if request.headers.get("HX-Request"):
                return {"error": "Authentication required"}, 401
            if request.content_type and "json" in request.content_type:
                return {"error": "Authentication required"}, 401
            return redirect(url_for("page_bp.login_page"))

        g.user = user
        return f(*args, **kwargs)

    return decorated_function


def require_role(role: TeamRole) -> Any:
    """Decorator factory for role-based access control.

    Must be used after @require_auth.

    Args:
        role: Required role.

    Returns:
        Decorator function.
    """
    def decorator(f: Any) -> Any:
        """Create role-checking wrapper.

        Args:
            f: Route function.

        Returns:
            Wrapped function.
        """
        @functools.wraps(f)
        def decorated_function(*args: Any, **kwargs: Any) -> Any:
            """Check role before executing route.

            Args:
                *args: Positional arguments.
                **kwargs: Keyword arguments.

            Returns:
                Route response or 403 error.
            """
            user = getattr(g, "user", None)
            if not user:
                return {"error": "Authentication required"}, 401

            # Check custom claims for team role
            team_id = kwargs.get("team_id", request.view_args.get("team_id", ""))
            user_roles = user.get("team_roles", {})
            user_role = user_roles.get(team_id, "")

            if user_role != role and user_role != TeamRole.ADMIN:
                return {"error": "Insufficient permissions"}, 403

            return f(*args, **kwargs)

        return decorated_function

    return decorator
