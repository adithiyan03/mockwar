"""Analytics dashboard routes."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify

from app.config import get_settings
from app.middleware.auth import require_auth
from app.models.schemas import TeamAnalytics
from app.repositories.task_repo import TaskRepository
from app.repositories.team_repo import MembershipRepository

dashboard_bp = Blueprint("dashboard_bp", __name__)


@dashboard_bp.route("/<team_id>", methods=["GET"])
@require_auth
def get_dashboard(team_id: str) -> Any:
    """Get analytics dashboard data for a team.

    Args:
        team_id: Team ID.

    Returns:
        JSON analytics data.
    """
    settings = get_settings()
    task_repo = TaskRepository()
    membership_repo = MembershipRepository()

    tasks_by_status = task_repo.count_by_status(team_id)
    members = membership_repo.get_team_members(team_id)

    # BigQuery analytics (fallback to defaults if unavailable)
    velocity = 0.0
    blocker_freq = 0.0
    participation = 0.0

    if settings.gcp_project_id:
        from app.integrations.bigquery import (
            query_blocker_frequency,
            query_participation_rate,
            query_team_velocity,
        )

        velocity_data = query_team_velocity(
            settings.gcp_project_id, settings.bigquery_dataset, team_id
        )
        velocity = sum(d.get("tasks_completed", 0) for d in velocity_data) / max(len(velocity_data), 1)

        blocker_freq = query_blocker_frequency(
            settings.gcp_project_id, settings.bigquery_dataset, team_id
        )

        participation = query_participation_rate(
            settings.gcp_project_id, settings.bigquery_dataset,
            team_id, len(members),
        )

    analytics = TeamAnalytics(
        team_id=team_id,
        velocity=velocity,
        blocker_frequency=blocker_freq,
        participation_rate=participation,
        avg_response_time_hours=0.0,
        tasks_by_status=tasks_by_status,
        updates_last_7_days=[],
        top_contributors=[],
    )
    return jsonify(analytics.model_dump(mode="json"))
