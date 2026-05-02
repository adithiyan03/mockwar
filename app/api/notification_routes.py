"""Notification routes."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify

from app.middleware.auth import require_auth
from app.repositories.notification_repo import NotificationRepository

notification_bp = Blueprint("notification_bp", __name__)


@notification_bp.route("", methods=["GET"])
@require_auth
def list_notifications() -> Any:
    """List notifications for the current user.

    Returns:
        JSON list of notifications.
    """
    repo = NotificationRepository()
    notifications = repo.get_user_notifications(g.user.get("uid", ""))
    return jsonify([n.model_dump(mode="json") for n in notifications])


@notification_bp.route("/unread-count", methods=["GET"])
@require_auth
def unread_count() -> Any:
    """Get unread notification count.

    Returns:
        JSON with count.
    """
    repo = NotificationRepository()
    count = repo.count_unread(g.user.get("uid", ""))
    return jsonify({"count": count})


@notification_bp.route("/<notification_id>/read", methods=["POST"])
@require_auth
def mark_read(notification_id: str) -> Any:
    """Mark a notification as read.

    Args:
        notification_id: Notification ID.

    Returns:
        JSON success response.
    """
    repo = NotificationRepository()
    repo.mark_as_read(notification_id)
    return jsonify({"status": "ok"})
