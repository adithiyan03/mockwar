"""Async update routes."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify, request

from app.middleware.auth import require_auth
from app.models.schemas import CreateUpdateRequest
from app.services.update_service import UpdateService

update_bp = Blueprint("update_bp", __name__)


@update_bp.route("/<team_id>", methods=["POST"])
@require_auth
def create_update(team_id: str) -> Any:
    """Post an async update.

    Args:
        team_id: Team ID.

    Returns:
        JSON update response.
    """
    data = request.get_json(silent=True) or {}
    req = CreateUpdateRequest(**data)
    service = UpdateService()
    update = service.create_update(team_id, req, g.user)
    return jsonify(update.model_dump(mode="json")), 201


@update_bp.route("/<team_id>", methods=["GET"])
@require_auth
def list_updates(team_id: str) -> Any:
    """List updates for a team.

    Args:
        team_id: Team ID.

    Returns:
        JSON list of updates.
    """
    limit = request.args.get("limit", "20", type=str)
    service = UpdateService()
    updates = service.list_updates(team_id, g.user.get("uid", ""), limit=int(limit))
    return jsonify([u.model_dump(mode="json") for u in updates])
