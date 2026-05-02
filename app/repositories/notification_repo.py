"""Notification repository for Firestore notification access."""

from __future__ import annotations

from app.constants import COLLECTION_NOTIFICATIONS
from app.models.documents import NotificationDocument
from app.repositories.base import BaseRepository


class NotificationRepository(BaseRepository):
    """Repository for notification operations."""

    def __init__(self, project_id: str = "") -> None:
        """Initialize notification repository.

        Args:
            project_id: GCP project ID.
        """
        super().__init__(COLLECTION_NOTIFICATIONS, project_id)

    def create_notification(self, notification: NotificationDocument) -> str:
        """Create a new notification.

        Args:
            notification: Notification document data.

        Returns:
            The generated notification ID.
        """
        data = notification.model_dump()
        data.pop("id", None)
        return self.create(data)

    def get_user_notifications(
        self,
        user_id: str,
        limit: int = 20,
        unread_only: bool = False,
    ) -> list[NotificationDocument]:
        """Get notifications for a user.

        Args:
            user_id: User UID.
            limit: Maximum notifications to return.
            unread_only: If True, return only unread notifications.

        Returns:
            List of notifications.
        """
        filters: list[tuple[str, str, str | bool]] = [("user_id", "==", user_id)]
        if unread_only:
            filters.append(("read", "==", False))

        results = self.query(
            filters=filters,
            order_by="created_at",
            direction="DESCENDING",
            limit=limit,
        )
        return [NotificationDocument(**r) for r in results]

    def mark_as_read(self, notification_id: str) -> None:
        """Mark a notification as read.

        Args:
            notification_id: Notification document ID.
        """
        self.update(notification_id, {"read": True})

    def mark_all_as_read(self, user_id: str) -> int:
        """Mark all notifications as read for a user.

        Args:
            user_id: User UID.

        Returns:
            Number of notifications marked as read.
        """
        unread = self.get_user_notifications(user_id, limit=100, unread_only=True)
        for notification in unread:
            if notification.id:
                self.mark_as_read(notification.id)
        return len(unread)

    def count_unread(self, user_id: str) -> int:
        """Count unread notifications for a user.

        Args:
            user_id: User UID.

        Returns:
            Number of unread notifications.
        """
        return self.count(
            filters=[
                ("user_id", "==", user_id),
                ("read", "==", False),
            ],
        )
