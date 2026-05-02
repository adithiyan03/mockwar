"""Decision service — business logic for the decisions log."""

from __future__ import annotations

import logging
from typing import Any

from app.config import get_settings
from app.middleware.error_handler import ForbiddenError
from app.models.documents import DecisionDocument
from app.models.schemas import CreateDecisionRequest, DecisionResponse
from app.repositories.decision_repo import DecisionRepository
from app.repositories.team_repo import MembershipRepository
from app.utils.helpers import utc_now

logger = logging.getLogger(__name__)


class DecisionService:
    """Service for decision log operations.

    Attributes:
        decision_repo: Decision repository instance.
        membership_repo: Membership repository instance.
    """

    def __init__(self) -> None:
        """Initialize decision service with repositories."""
        self.decision_repo = DecisionRepository()
        self.membership_repo = MembershipRepository()

    def create_decision(
        self,
        team_id: str,
        request: CreateDecisionRequest,
        user: dict[str, Any],
    ) -> DecisionResponse:
        """Log a new decision.

        Args:
            team_id: Team ID.
            request: Decision creation request.
            user: Authenticated user claims.

        Returns:
            Created decision response.

        Raises:
            ForbiddenError: If user is not a team member.
        """
        user_id: str = user.get("uid", "")
        display_name: str = user.get("name", user.get("email", ""))

        if not self.membership_repo.is_member(team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        decision = DecisionDocument(
            team_id=team_id,
            title=request.title,
            description=request.description,
            decided_by=user_id,
            decided_by_name=display_name,
            context=request.context,
            created_at=utc_now(),
        )

        decision_id = self.decision_repo.create_decision(decision)

        # Generate embedding for semantic search
        settings = get_settings()
        if settings.gcp_project_id:
            self._generate_embedding(
                decision_id, team_id,
                f"{request.title} {request.description} {request.context}",
            )

        logger.info("Decision logged: %s in team %s", decision_id, team_id)

        return DecisionResponse(
            id=decision_id,
            team_id=team_id,
            title=request.title,
            description=request.description,
            decided_by=user_id,
            decided_by_name=display_name,
            context=request.context,
            created_at=decision.created_at,
        )

    def list_decisions(
        self,
        team_id: str,
        user_id: str,
        limit: int = 20,
    ) -> list[DecisionResponse]:
        """List decisions for a team.

        Args:
            team_id: Team ID.
            user_id: Requesting user ID.
            limit: Maximum decisions to return.

        Returns:
            List of decision responses.

        Raises:
            ForbiddenError: If user is not a team member.
        """
        if not self.membership_repo.is_member(team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        decisions = self.decision_repo.list_team_decisions(team_id, limit=limit)

        return [
            DecisionResponse(
                id=d.id,
                team_id=d.team_id,
                title=d.title,
                description=d.description,
                decided_by=d.decided_by,
                decided_by_name=d.decided_by_name,
                context=d.context,
                created_at=d.created_at,
            )
            for d in decisions
        ]

    def _generate_embedding(self, decision_id: str, team_id: str, text: str) -> None:
        """Generate and store an embedding for a decision.

        Args:
            decision_id: Decision document ID.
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
            db.collection("embeddings").document(decision_id).set({
                "team_id": team_id,
                "type": "decision",
                "embedding": embedding,
                "created_at": utc_now(),
            })

        except Exception:
            logger.exception("Failed to generate embedding for decision %s", decision_id)
