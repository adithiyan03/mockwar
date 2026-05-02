"""Unit tests for error handler middleware."""

from __future__ import annotations

from app.middleware.error_handler import AppError, ConflictError, ForbiddenError, NotFoundError


class TestAppError:
    """Tests for AppError."""

    def test_default_status_code(self) -> None:
        """Test default status code is 400."""
        error = AppError("test error")
        assert error.status_code == 400
        assert error.message == "test error"

    def test_custom_status_code(self) -> None:
        """Test custom status code."""
        error = AppError("test", status_code=500)
        assert error.status_code == 500


class TestNotFoundError:
    """Tests for NotFoundError."""

    def test_status_code(self) -> None:
        """Test status code is 404."""
        error = NotFoundError()
        assert error.status_code == 404

    def test_custom_message(self) -> None:
        """Test custom message."""
        error = NotFoundError("Team not found")
        assert error.message == "Team not found"


class TestForbiddenError:
    """Tests for ForbiddenError."""

    def test_status_code(self) -> None:
        """Test status code is 403."""
        error = ForbiddenError()
        assert error.status_code == 403


class TestConflictError:
    """Tests for ConflictError."""

    def test_status_code(self) -> None:
        """Test status code is 409."""
        error = ConflictError()
        assert error.status_code == 409
