"""Update repository for Firestore async update access."""

from __future__ import annotations

from datetime import datetime

from app.constants import COLLECTION_UPDATES
from app.models.documents import UpdateDocument
from app.repositories.base import BaseRepository
from app.utils.helpers import hours_ago


class UpdateRepository(BaseRepository):
    """Repository for async update operations."""

    def __init__(self, project_id: str = "") -> None:
        """Initialize update repository.

        Args:
            project_id: GCP project ID.
        """
        super().__init__(COLLECTION_UPDATES, project_id)

    def create_update(self, update: UpdateDocument) -> str:
        """Create a new async update.

        Args:
            update: Update document data.

        Returns:
            The generated update ID.
        """
        data = update.model_dump()
        data.pop("id", None)
        return self.create(data)

    def get_update(self, update_id: str) -> UpdateDocument | None:
        """Get an update by ID.

        Args:
            update_id: Update document ID.

        Returns:
            UpdateDocument or None.
        """
        data = self.get(update_id)
        if not data:
            return None
        return UpdateDocument(**data)

    def list_team_updates(
        self,
        team_id: str,
        limit: int = 20,
        start_after: datetime | None = None,
    ) -> list[UpdateDocument]:
        """List updates for a team, newest first.

        Args:
            team_id: Team ID.
            limit: Maximum updates to return.
            start_after: Pagination cursor.

        Returns:
            List of updates.
        """
        results = self.query(
            filters=[("team_id", "==", team_id)],
            order_by="created_at",
            direction="DESCENDING",
            limit=limit,
            start_after={"created_at": start_after} if start_after else None,
        )
        return [UpdateDocument(**r) for r in results]

    def get_last_24h_updates(self, team_id: str) -> list[UpdateDocument]:
        """Get all updates from the last 24 hours for a team.

        Args:
            team_id: Team ID.

        Returns:
            List of recent updates.
        """
        cutoff = hours_ago(24)
        results = self.query(
            filters=[
                ("team_id", "==", team_id),
                ("created_at", ">=", cutoff),
            ],
            order_by="created_at",
            direction="DESCENDING",
            limit=100,
        )
        return [UpdateDocument(**r) for r in results]

    def count_user_updates(self, team_id: str, user_id: str, since: datetime) -> int:
        """Count updates by a user since a given time.

        Args:
            team_id: Team ID.
            user_id: User UID.
            since: Count updates after this time.

        Returns:
            Number of updates.
        """
        return self.count(
            filters=[
                ("team_id", "==", team_id),
                ("author_id", "==", user_id),
                ("created_at", ">=", since),
            ],
        )
