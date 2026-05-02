"""Centralized error handling for Flask.

Provides clean JSON/HTML error responses and structured logging
for all unhandled exceptions and HTTP errors.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from flask import jsonify, render_template, request
from pydantic import ValidationError

if TYPE_CHECKING:
    from flask import Flask

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Application-level error with HTTP status code.

    Attributes:
        message: Human-readable error message.
        status_code: HTTP status code.
        details: Optional additional details.
    """

    def __init__(
        self,
        message: str,
        status_code: int = 400,
        details: dict[str, Any] | None = None,
    ) -> None:
        """Initialize AppError.

        Args:
            message: Error message.
            status_code: HTTP status code.
            details: Optional error details.
        """
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details or {}


class NotFoundError(AppError):
    """Resource not found error."""

    def __init__(self, message: str = "Resource not found") -> None:
        """Initialize NotFoundError.

        Args:
            message: Error message.
        """
        super().__init__(message, status_code=404)


class ForbiddenError(AppError):
    """Access forbidden error."""

    def __init__(self, message: str = "Access forbidden") -> None:
        """Initialize ForbiddenError.

        Args:
            message: Error message.
        """
        super().__init__(message, status_code=403)


class ConflictError(AppError):
    """Resource conflict error."""

    def __init__(self, message: str = "Resource conflict") -> None:
        """Initialize ConflictError.

        Args:
            message: Error message.
        """
        super().__init__(message, status_code=409)


def _is_api_request() -> bool:
    """Check if the request expects a JSON response.

    Returns:
        True if the request is an API/HTMX request.
    """
    if request.headers.get("HX-Request"):
        return False
    content_type = request.content_type or ""
    accept = request.headers.get("Accept", "")
    return "json" in content_type or "json" in accept


def _error_response(message: str, status_code: int, details: dict[str, Any] | None = None) -> Any:
    """Create an error response (JSON or HTML).

    Args:
        message: Error message.
        status_code: HTTP status code.
        details: Optional error details.

    Returns:
        Flask response tuple.
    """
    if _is_api_request():
        body: dict[str, Any] = {"error": message, "status": status_code}
        if details:
            body["details"] = details
        return jsonify(body), status_code

    return render_template(
        "error.html",
        error_code=status_code,
        error_message=message,
    ), status_code


def register_error_handlers(app: Flask) -> None:
    """Register all error handlers on the Flask app.

    Args:
        app: Flask application instance.
    """

    @app.errorhandler(AppError)
    def handle_app_error(error: AppError) -> Any:
        """Handle AppError exceptions.

        Args:
            error: The AppError exception.

        Returns:
            Error response.
        """
        logger.warning("AppError: %s (status=%d)", error.message, error.status_code)
        return _error_response(error.message, error.status_code, error.details)

    @app.errorhandler(ValidationError)
    def handle_validation_error(error: ValidationError) -> Any:
        """Handle Pydantic ValidationError.

        Args:
            error: The ValidationError exception.

        Returns:
            Error response with validation details.
        """
        logger.warning("Validation error: %s", str(error))
        details = {"validation_errors": error.errors()}
        return _error_response("Invalid request data", 422, details)

    @app.errorhandler(400)
    def handle_400(error: Any) -> Any:
        """Handle 400 Bad Request.

        Args:
            error: The error.

        Returns:
            Error response.
        """
        return _error_response("Bad request", 400)

    @app.errorhandler(401)
    def handle_401(error: Any) -> Any:
        """Handle 401 Unauthorized.

        Args:
            error: The error.

        Returns:
            Error response.
        """
        return _error_response("Authentication required", 401)

    @app.errorhandler(403)
    def handle_403(error: Any) -> Any:
        """Handle 403 Forbidden.

        Args:
            error: The error.

        Returns:
            Error response.
        """
        return _error_response("Access forbidden", 403)

    @app.errorhandler(404)
    def handle_404(error: Any) -> Any:
        """Handle 404 Not Found.

        Args:
            error: The error.

        Returns:
            Error response.
        """
        return _error_response("Page not found", 404)

    @app.errorhandler(429)
    def handle_429(error: Any) -> Any:
        """Handle 429 Too Many Requests.

        Args:
            error: The error.

        Returns:
            Error response.
        """
        return _error_response("Too many requests. Please try again later.", 429)

    @app.errorhandler(500)
    def handle_500(error: Any) -> Any:
        """Handle 500 Internal Server Error.

        Args:
            error: The error.

        Returns:
            Error response.
        """
        logger.exception("Internal server error: %s", str(error))
        return _error_response("Internal server error", 500)
