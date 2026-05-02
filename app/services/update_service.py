"""Update service — business logic for async updates."""

from __future__ import annotations

import logging
from typing import Any

from app.config import get_settings
from app.middleware.error_handler import ForbiddenError
from app.models.documents import UpdateDocument
from app.models.schemas import CreateUpdateRequest, UpdateResponse
from app.repositories.team_repo import MembershipRepository
from app.repositories.update_repo import UpdateRepository
from app.utils.helpers import utc_now

logger = logging.getLogger(__name__)


class UpdateService:
    """Service for async update operations.

    Attributes:
        update_repo: Update repository instance.
        membership_repo: Membership repository instance.
    """

    def __init__(self) -> None:
        """Initialize update service with repositories."""
        self.update_repo = UpdateRepository()
        self.membership_repo = MembershipRepository()

    def create_update(
        self,
        team_id: str,
        request: CreateUpdateRequest,
        user: dict[str, Any],
    ) -> UpdateResponse:
        """Create a new async update.

        Args:
            team_id: Team ID.
            request: Update creation request.
            user: Authenticated user claims.

        Returns:
            Created update response.

        Raises:
            ForbiddenError: If user is not a team member.
        """
        user_id: str = user.get("uid", "")
        display_name: str = user.get("name", user.get("email", ""))

        if not self.membership_repo.is_member(team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        # DLP scan if enabled
        settings = get_settings()
        content_to_scan = f"{request.yesterday} {request.today} {request.blockers}"

        if settings.dlp_enabled and settings.gcp_project_id:
            from app.integrations.dlp import scan_content

            scan_result = scan_content(settings.gcp_project_id, content_to_scan)
            if scan_result.has_pii:
                logger.warning("PII detected in update by user %s", user_id)

        update = UpdateDocument(
            team_id=team_id,
            author_id=user_id,
            author_name=display_name,
            yesterday=request.yesterday,
            today=request.today,
            blockers=request.blockers,
            created_at=utc_now(),
        )

        update_id = self.update_repo.create_update(update)

        # Generate embedding for vector search
        if settings.gcp_project_id:
            self._generate_embedding(update_id, team_id, content_to_scan)

        logger.info("Update created: %s in team %s", update_id, team_id)

        return UpdateResponse(
            id=update_id,
            team_id=team_id,
            author_id=user_id,
            author_name=display_name,
            yesterday=request.yesterday,
            today=request.today,
            blockers=request.blockers,
            attachments=[],
            created_at=update.created_at,
        )

    def list_updates(
        self,
        team_id: str,
        user_id: str,
        limit: int = 20,
    ) -> list[UpdateResponse]:
        """List updates for a team.

        Args:
            team_id: Team ID.
            user_id: Requesting user ID.
            limit: Maximum updates to return.

        Returns:
            List of update responses.

        Raises:
            ForbiddenError: If user is not a team member.
        """
        if not self.membership_repo.is_member(team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        updates = self.update_repo.list_team_updates(team_id, limit=limit)

        return [
            UpdateResponse(
                id=u.id,
                team_id=u.team_id,
                author_id=u.author_id,
                author_name=u.author_name,
                yesterday=u.yesterday,
                today=u.today,
                blockers=u.blockers,
                attachments=u.attachments,
                created_at=u.created_at,
            )
            for u in updates
        ]

    def _generate_embedding(self, update_id: str, team_id: str, text: str) -> None:
        """Generate and store an embedding for an update.

        Args:
            update_id: Update document ID.
            team_id: Team ID.
            text: Text to embed.
        """
        try:
            settings = get_settings()
            from app.integrations.vector_search import generate_embedding

            embedding = generate_embedding(
                settings.gcp_project_id,
                settings.vertex_ai_location,
                settings.embedding_model,
                text,
            )

            from app.repositories.base import get_firestore_client

            db = get_firestore_client()
            db.collection("embeddings").document(update_id).set({
                "team_id": team_id,
                "type": "update",
                "embedding": embedding,
                "created_at": utc_now(),
            })

        except Exception:
            logger.exception("Failed to generate embedding for update %s", update_id)
