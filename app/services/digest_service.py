"""Digest service — business logic for AI daily digest generation."""

from __future__ import annotations

import logging
from typing import Any

from app.config import get_settings
from app.middleware.error_handler import ForbiddenError, NotFoundError
from app.models.documents import DigestDocument
from app.models.schemas import DigestResponse
from app.repositories.digest_repo import DigestRepository
from app.repositories.task_repo import TaskRepository
from app.repositories.team_repo import MembershipRepository, TeamRepository
from app.repositories.update_repo import UpdateRepository
from app.utils.helpers import utc_now

logger = logging.getLogger(__name__)


class DigestService:
    """Service for AI digest generation and retrieval."""

    def __init__(self) -> None:
        """Initialize digest service."""
        self.digest_repo = DigestRepository()
        self.update_repo = UpdateRepository()
        self.task_repo = TaskRepository()
        self.team_repo = TeamRepository()
        self.membership_repo = MembershipRepository()

    def generate_digest(self, team_id: str) -> DigestResponse:
        """Generate a new AI digest for a team.

        Args:
            team_id: Team ID.

        Returns:
            Generated digest response.
        """
        team = self.team_repo.get_team(team_id)
        if not team:
            raise NotFoundError("Team not found")

        settings = get_settings()
        updates = self.update_repo.get_last_24h_updates(team_id)
        tasks = self.task_repo.list_team_tasks(team_id)

        updates_text = "\n".join(
            f"- {u.author_name}: Yesterday={u.yesterday}, Today={u.today}, Blockers={u.blockers}"
            for u in updates
        ) or "No updates."

        tasks_text = "\n".join(
            f"- [{t.status.value}] {t.title} (Owner: {t.owner_name or 'Unassigned'})"
            for t in tasks
        ) or "No tasks."

        from app.integrations.gemini import generate_digest

        output = generate_digest(
            project_id=settings.gcp_project_id,
            location=settings.vertex_ai_location,
            model_name=settings.digest_model,
            updates_text=updates_text,
            tasks_text=tasks_text,
            team_name=team.name,
        )

        digest = DigestDocument(
            team_id=team_id, summary=output.summary,
            blockers=output.blockers, decisions_needed=output.decisions_needed,
            suggested_priorities=output.suggested_priorities,
            generated_at=utc_now(), model_used=settings.digest_model,
        )
        digest_id = self.digest_repo.save_digest(digest)

        return DigestResponse(
            id=digest_id, team_id=team_id, summary=output.summary,
            blockers=output.blockers, decisions_needed=output.decisions_needed,
            suggested_priorities=output.suggested_priorities,
            generated_at=digest.generated_at, model_used=settings.digest_model,
        )

    def get_latest_digest(self, team_id: str, user_id: str) -> DigestResponse | None:
        """Get the latest digest for a team.

        Args:
            team_id: Team ID.
            user_id: Requesting user ID.

        Returns:
            Latest digest or None.
        """
        if not self.membership_repo.is_member(team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        digest = self.digest_repo.get_latest_digest(team_id)
        if not digest:
            return None

        return DigestResponse(
            id=digest.id, team_id=digest.team_id, summary=digest.summary,
            blockers=digest.blockers, decisions_needed=digest.decisions_needed,
            suggested_priorities=digest.suggested_priorities,
            generated_at=digest.generated_at, model_used=digest.model_used,
        )
