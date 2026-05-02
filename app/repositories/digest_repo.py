"""Digest repository for Firestore digest access."""

from __future__ import annotations

from app.constants import COLLECTION_DIGESTS
from app.models.documents import DigestDocument
from app.repositories.base import BaseRepository


class DigestRepository(BaseRepository):
    """Repository for AI-generated digest operations."""

    def __init__(self, project_id: str = "") -> None:
        """Initialize digest repository.

        Args:
            project_id: GCP project ID.
        """
        super().__init__(COLLECTION_DIGESTS, project_id)

    def save_digest(self, digest: DigestDocument) -> str:
        """Save a generated digest.

        Args:
            digest: Digest document data.

        Returns:
            The generated digest ID.
        """
        data = digest.model_dump()
        data.pop("id", None)
        return self.create(data)

    def get_latest_digest(self, team_id: str) -> DigestDocument | None:
        """Get the most recent digest for a team.

        Args:
            team_id: Team ID.

        Returns:
            Latest DigestDocument or None.
        """
        results = self.query(
            filters=[("team_id", "==", team_id)],
            order_by="generated_at",
            direction="DESCENDING",
            limit=1,
        )
        if not results:
            return None
        return DigestDocument(**results[0])

    def list_team_digests(
        self,
        team_id: str,
        limit: int = 10,
    ) -> list[DigestDocument]:
        """List digests for a team, newest first.

        Args:
            team_id: Team ID.
            limit: Maximum digests to return.

        Returns:
            List of digests.
        """
        results = self.query(
            filters=[("team_id", "==", team_id)],
            order_by="generated_at",
            direction="DESCENDING",
            limit=limit,
        )
        return [DigestDocument(**r) for r in results]
