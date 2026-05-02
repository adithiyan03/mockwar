"""Digest generation job — triggered by Cloud Scheduler."""

from __future__ import annotations

import logging
from typing import Any

from flask import Blueprint, jsonify

from app.services.digest_service import DigestService

logger = logging.getLogger(__name__)

digest_job_bp = Blueprint("digest_job_bp", __name__)


@digest_job_bp.route("/digest/<team_id>", methods=["POST"])
def run_digest_job(team_id: str) -> Any:
    """Generate a daily digest for a team.

    Called by Cloud Scheduler with OIDC auth.

    Args:
        team_id: Team ID.

    Returns:
        JSON response.
    """
    logger.info("Digest job triggered for team: %s", team_id)

    try:
        service = DigestService()
        digest = service.generate_digest(team_id)
        logger.info("Digest generated successfully: %s", digest.id)
        return jsonify({"status": "ok", "digest_id": digest.id}), 200

    except Exception:
        logger.exception("Digest job failed for team: %s", team_id)
        return jsonify({"status": "error"}), 500
