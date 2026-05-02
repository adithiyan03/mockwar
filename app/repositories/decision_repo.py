"""Decision repository for Firestore decision log access."""

from __future__ import annotations

from app.constants import COLLECTION_DECISIONS
from app.models.documents import DecisionDocument
from app.repositories.base import BaseRepository


class DecisionRepository(BaseRepository):
    """Repository for decision log operations."""

    def __init__(self, project_id: str = "") -> None:
        """Initialize decision repository.

        Args:
            project_id: GCP project ID.
        """
        super().__init__(COLLECTION_DECISIONS, project_id)

    def create_decision(self, decision: DecisionDocument) -> str:
        """Create a new decision log entry.

        Args:
            decision: Decision document data.

        Returns:
            The generated decision ID.
        """
        data = decision.model_dump()
        data.pop("id", None)
        return self.create(data)

    def get_decision(self, decision_id: str) -> DecisionDocument | None:
        """Get a decision by ID.

        Args:
            decision_id: Decision document ID.

        Returns:
            DecisionDocument or None.
        """
        data = self.get(decision_id)
        if not data:
            return None
        return DecisionDocument(**data)

    def list_team_decisions(
        self,
        team_id: str,
        limit: int = 20,
    ) -> list[DecisionDocument]:
        """List decisions for a team, newest first.

        Args:
            team_id: Team ID.
            limit: Maximum decisions to return.

        Returns:
            List of decisions.
        """
        results = self.query(
            filters=[("team_id", "==", team_id)],
            order_by="created_at",
            direction="DESCENDING",
            limit=limit,
        )
        return [DecisionDocument(**r) for r in results]
