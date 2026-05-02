"""Task management routes."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify, render_template, request

from app.middleware.auth import require_auth
from app.models.schemas import CreateTaskRequest, UpdateTaskStatusRequest
from app.services.task_service import TaskService

task_bp = Blueprint("task_bp", __name__)


@task_bp.route("/<team_id>", methods=["POST"])
@require_auth
def create_task(team_id: str) -> Any:
    """Create a new task.

    Args:
        team_id: Team ID.

    Returns:
        JSON or HTML task response.
    """
    data = request.get_json(silent=True) or {}
    req = CreateTaskRequest(**data)
    service = TaskService()
    task = service.create_task(team_id, req, g.user)

    if request.headers.get("HX-Request"):
        return render_template("partials/task_card.html", task=task)

    return jsonify(task.model_dump(mode="json")), 201


@task_bp.route("/<team_id>", methods=["GET"])
@require_auth
def list_tasks(team_id: str) -> Any:
    """List tasks for a team grouped by status.

    Args:
        team_id: Team ID.

    Returns:
        JSON grouped tasks.
    """
    service = TaskService()
    grouped = service.list_tasks(team_id, g.user.get("uid", ""))

    if request.headers.get("HX-Request"):
        return render_template("partials/task_board.html", tasks=grouped)

    serialized = {
        k: [t.model_dump(mode="json") for t in v]
        for k, v in grouped.items()
    }
    return jsonify(serialized)


@task_bp.route("/<task_id>/status", methods=["PATCH"])
@require_auth
def update_task_status(task_id: str) -> Any:
    """Update a task's status.

    Args:
        task_id: Task ID.

    Returns:
        JSON or HTML task response.
    """
    data = request.get_json(silent=True) or {}
    req = UpdateTaskStatusRequest(**data)
    service = TaskService()
    task = service.update_task_status(task_id, req, g.user)

    if request.headers.get("HX-Request"):
        return render_template("partials/task_card.html", task=task)

    return jsonify(task.model_dump(mode="json"))
