"""Team management routes."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify, request

from app.middleware.auth import require_auth
from app.models.schemas import CreateTeamRequest, InviteMemberRequest
from app.services.team_service import TeamService

team_bp = Blueprint("team_bp", __name__)


@team_bp.route("", methods=["POST"])
@require_auth
def create_team() -> Any:
    """Create a new team.

    Returns:
        JSON team response.
    """
    data = request.get_json(silent=True) or {}
    req = CreateTeamRequest(**data)
    service = TeamService()
    team = service.create_team(req, g.user)
    return jsonify(team.model_dump(mode="json")), 201


@team_bp.route("", methods=["GET"])
@require_auth
def list_teams() -> Any:
    """List the current user's teams.

    Returns:
        JSON list of teams.
    """
    service = TeamService()
    teams = service.list_user_teams(g.user.get("uid", ""))
    return jsonify([t.model_dump(mode="json") for t in teams])


@team_bp.route("/<team_id>", methods=["GET"])
@require_auth
def get_team(team_id: str) -> Any:
    """Get a team by ID.

    Args:
        team_id: Team ID.

    Returns:
        JSON team response.
    """
    service = TeamService()
    team = service.get_team(team_id, g.user.get("uid", ""))
    return jsonify(team.model_dump(mode="json"))


@team_bp.route("/<team_id>/invite", methods=["POST"])
@require_auth
def invite_member(team_id: str) -> Any:
    """Invite a member to a team.

    Args:
        team_id: Team ID.

    Returns:
        JSON response with membership ID.
    """
    data = request.get_json(silent=True) or {}
    req = InviteMemberRequest(**data)
    service = TeamService()
    membership_id = service.invite_member(
        team_id, req.email, req.role, g.user.get("uid", "")
    )
    return jsonify({"membership_id": membership_id}), 201
