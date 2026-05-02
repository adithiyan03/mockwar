"""Decision log routes."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify, request

from app.middleware.auth import require_auth
from app.models.schemas import CreateDecisionRequest
from app.services.decision_service import DecisionService

decision_bp = Blueprint("decision_bp", __name__)


@decision_bp.route("/<team_id>", methods=["POST"])
@require_auth
def create_decision(team_id: str) -> Any:
    """Log a new decision.

    Args:
        team_id: Team ID.

    Returns:
        JSON decision response.
    """
    data = request.get_json(silent=True) or {}
    req = CreateDecisionRequest(**data)
    service = DecisionService()
    decision = service.create_decision(team_id, req, g.user)
    return jsonify(decision.model_dump(mode="json")), 201


@decision_bp.route("/<team_id>", methods=["GET"])
@require_auth
def list_decisions(team_id: str) -> Any:
    """List decisions for a team.

    Args:
        team_id: Team ID.

    Returns:
        JSON list of decisions.
    """
    service = DecisionService()
    decisions = service.list_decisions(team_id, g.user.get("uid", ""))
    return jsonify([d.model_dump(mode="json") for d in decisions])
