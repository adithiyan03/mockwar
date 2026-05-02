"""Notification fanout job — processes Cloud Tasks queue items."""

from __future__ import annotations

import logging
from typing import Any

from flask import Blueprint, jsonify, request

from app.models.documents import NotificationDocument
from app.repositories.notification_repo import NotificationRepository
from app.utils.helpers import utc_now

logger = logging.getLogger(__name__)

notify_job_bp = Blueprint("notify_job_bp", __name__)


@notify_job_bp.route("/notify", methods=["POST"])
def process_notification() -> Any:
    """Process a notification task from Cloud Tasks.

    Returns:
        JSON response.
    """
    data = request.get_json(silent=True) or {}

    try:
        notification = NotificationDocument(
            user_id=data.get("user_id", ""),
            team_id=data.get("team_id", ""),
            type=data.get("type", ""),
            title=data.get("title", ""),
            message=data.get("message", ""),
            link=data.get("link", ""),
            created_at=utc_now(),
        )

        repo = NotificationRepository()
        notification_id = repo.create_notification(notification)

        logger.info("Notification created: %s for user %s", notification_id, data.get("user_id"))
        return jsonify({"status": "ok", "notification_id": notification_id}), 200

    except Exception:
        logger.exception("Notification processing failed")
        return jsonify({"status": "error"}), 500
