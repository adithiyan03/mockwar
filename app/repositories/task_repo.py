"""Task repository for Firestore task access."""

from __future__ import annotations

from app.constants import COLLECTION_TASKS, TaskStatus
from app.models.documents import TaskDocument
from app.repositories.base import BaseRepository


class TaskRepository(BaseRepository):
    """Repository for task document operations."""

    def __init__(self, project_id: str = "") -> None:
        """Initialize task repository.

        Args:
            project_id: GCP project ID.
        """
        super().__init__(COLLECTION_TASKS, project_id)

    def create_task(self, task: TaskDocument) -> str:
        """Create a new task.

        Args:
            task: Task document data.

        Returns:
            The generated task ID.
        """
        data = task.model_dump()
        data.pop("id", None)
        return self.create(data)

    def get_task(self, task_id: str) -> TaskDocument | None:
        """Get a task by ID.

        Args:
            task_id: Task document ID.

        Returns:
            TaskDocument or None.
        """
        data = self.get(task_id)
        if not data:
            return None
        return TaskDocument(**data)

    def list_team_tasks(self, team_id: str) -> list[TaskDocument]:
        """Get all tasks for a team.

        Args:
            team_id: Team ID.

        Returns:
            List of tasks.
        """
        results = self.query(
            filters=[("team_id", "==", team_id)],
            order_by="created_at",
            direction="DESCENDING",
            limit=100,
        )
        return [TaskDocument(**r) for r in results]

    def get_tasks_by_status(self, team_id: str, status: TaskStatus) -> list[TaskDocument]:
        """Get tasks for a team filtered by status.

        Args:
            team_id: Team ID.
            status: Task status to filter by.

        Returns:
            List of matching tasks.
        """
        results = self.query(
            filters=[
                ("team_id", "==", team_id),
                ("status", "==", status.value),
            ],
            order_by="created_at",
            direction="DESCENDING",
            limit=100,
        )
        return [TaskDocument(**r) for r in results]

    def update_status(self, task_id: str, status: TaskStatus) -> None:
        """Update a task's status.

        Args:
            task_id: Task document ID.
            status: New task status.
        """
        from app.utils.helpers import utc_now

        self.update(task_id, {
            "status": status.value,
            "updated_at": utc_now(),
        })

    def count_by_status(self, team_id: str) -> dict[str, int]:
        """Count tasks per status for a team.

        Args:
            team_id: Team ID.

        Returns:
            Dictionary mapping status to count.
        """
        counts: dict[str, int] = {}
        for status in TaskStatus:
            counts[status.value] = self.count(
                filters=[
                    ("team_id", "==", team_id),
                    ("status", "==", status.value),
                ],
            )
        return counts
