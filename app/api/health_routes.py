"""Health check routes."""

from __future__ import annotations

from flask import Blueprint, jsonify

health_bp = Blueprint("health_bp", __name__)


@health_bp.route("/health", methods=["GET"])
def health_check() -> tuple[dict[str, str], int]:
    """Health check endpoint for Cloud Run.

    Returns:
        JSON response with status.
    """
    return jsonify({"status": "healthy", "service": "syncflow"}), 200
