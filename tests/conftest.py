"""Shared test fixtures and configuration."""

from __future__ import annotations

from typing import Any, Generator
from unittest.mock import MagicMock, patch

import pytest
from flask import Flask
from flask.testing import FlaskClient

from app.factory import create_app


@pytest.fixture
def app() -> Generator[Flask, None, None]:
    """Create a test Flask application.

    Yields:
        Configured test Flask app.
    """
    with patch("app.factory._init_logging"):
        test_app = create_app(settings_override={
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
            "SECRET_KEY": "test-secret-key",
        })
        test_app.config["TESTING"] = True
        yield test_app


@pytest.fixture
def client(app: Flask) -> FlaskClient:
    """Create a test client.

    Args:
        app: Test Flask app.

    Returns:
        Flask test client.
    """
    return app.test_client()


@pytest.fixture
def auth_headers() -> dict[str, str]:
    """Create mock authenticated request headers.

    Returns:
        Headers dict with mock Bearer token.
    """
    return {
        "Authorization": "Bearer test-token-123",
        "Content-Type": "application/json",
    }


@pytest.fixture
def mock_user() -> dict[str, Any]:
    """Create a mock authenticated user.

    Returns:
        Mock user claims dict.
    """
    return {
        "uid": "test-user-123",
        "email": "test@example.com",
        "name": "Test User",
        "picture": "",
    }


@pytest.fixture
def mock_firestore() -> Generator[MagicMock, None, None]:
    """Mock the Firestore client.

    Yields:
        Mock Firestore client.
    """
    with patch("app.repositories.base.get_firestore_client") as mock:
        client = MagicMock()
        mock.return_value = client
        yield client
