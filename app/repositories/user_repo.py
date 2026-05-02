"""User repository for Firestore user document access."""

from __future__ import annotations

from typing import Any

from app.constants import COLLECTION_USERS
from app.models.documents import UserDocument
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    """Repository for user document operations."""

    def __init__(self, project_id: str = "") -> None:
        """Initialize user repository.

        Args:
            project_id: GCP project ID.
        """
        super().__init__(COLLECTION_USERS, project_id)

    def create_or_update(self, user: UserDocument) -> str:
        """Create or update a user document.

        Args:
            user: User document data.

        Returns:
            The user UID.
        """
        data = user.model_dump()
        data.pop("uid", None)
        self.collection.document(user.uid).set(data, merge=True)
        return user.uid

    def get_by_uid(self, uid: str) -> UserDocument | None:
        """Get a user by UID.

        Args:
            uid: Firebase Auth UID.

        Returns:
            UserDocument or None.
        """
        data = self.get(uid)
        if not data:
            return None
        data["uid"] = data.pop("id")
        return UserDocument(**data)

    def get_by_email(self, email: str) -> UserDocument | None:
        """Get a user by email address.

        Args:
            email: User email.

        Returns:
            UserDocument or None.
        """
        results = self.query(
            filters=[("email", "==", email)],
            limit=1,
        )
        if not results:
            return None
        data: dict[str, Any] = results[0]
        data["uid"] = data.pop("id")
        return UserDocument(**data)
