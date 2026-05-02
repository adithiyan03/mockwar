"""Digest routes."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify

from app.middleware.auth import require_auth
from app.services.digest_service import DigestService

digest_bp = Blueprint("digest_bp", __name__)


@digest_bp.route("/<team_id>/latest", methods=["GET"])
@require_auth
def get_latest_digest(team_id: str) -> Any:
    """Get the latest digest for a team.

    Args:
        team_id: Team ID.

    Returns:
        JSON digest response.
    """
    service = DigestService()
    digest = service.get_latest_digest(team_id, g.user.get("uid", ""))
    if not digest:
        return jsonify({"message": "No digest available yet"}), 404
    return jsonify(digest.model_dump(mode="json"))
