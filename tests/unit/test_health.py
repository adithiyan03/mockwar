"""Unit tests for the health check route."""

from __future__ import annotations

from flask.testing import FlaskClient


class TestHealthCheck:
    """Tests for the health check endpoint."""

    def test_health_returns_200(self, client: FlaskClient) -> None:
        """Test that health check returns 200."""
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_json(self, client: FlaskClient) -> None:
        """Test that health check returns JSON."""
        response = client.get("/health")
        data = response.get_json()
        assert data is not None
        assert data["status"] == "healthy"
        assert data["service"] == "syncflow"
