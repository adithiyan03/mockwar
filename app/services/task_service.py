"""Task service — business logic for Kanban task management."""

from __future__ import annotations

import logging
from typing import Any

from app.constants import TaskStatus
from app.middleware.error_handler import ForbiddenError, NotFoundError
from app.models.documents import TaskDocument
from app.models.schemas import CreateTaskRequest, TaskResponse, UpdateTaskStatusRequest
from app.repositories.task_repo import TaskRepository
from app.repositories.team_repo import MembershipRepository
from app.utils.helpers import utc_now

logger = logging.getLogger(__name__)


class TaskService:
    """Service for task management operations.

    Attributes:
        task_repo: Task repository instance.
        membership_repo: Membership repository instance.
    """

    def __init__(self) -> None:
        """Initialize task service with repositories."""
        self.task_repo = TaskRepository()
        self.membership_repo = MembershipRepository()

    def create_task(
        self,
        team_id: str,
        request: CreateTaskRequest,
        user: dict[str, Any],
    ) -> TaskResponse:
        """Create a new task.

        Args:
            team_id: Team ID.
            request: Task creation request.
            user: Authenticated user claims.

        Returns:
            Created task response.

        Raises:
            ForbiddenError: If user is not a team member.
        """
        user_id: str = user.get("uid", "")
        if not self.membership_repo.is_member(team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        task = TaskDocument(
            team_id=team_id,
            title=request.title,
            description=request.description,
            status=request.status,
            owner_id=request.owner_id,
            due_date=request.due_date,
            linked_update_id=request.linked_update_id,
            created_by=user_id,
            created_at=utc_now(),
            updated_at=utc_now(),
        )

        task_id = self.task_repo.create_task(task)
        logger.info("Task created: %s in team %s", task_id, team_id)

        return TaskResponse(
            id=task_id,
            team_id=team_id,
            title=request.title,
            description=request.description,
            status=request.status,
            owner_id=request.owner_id,
            owner_name="",
            due_date=request.due_date,
            linked_update_id=request.linked_update_id,
            created_by=user_id,
            created_at=task.created_at,
            updated_at=task.updated_at,
        )

    def update_task_status(
        self,
        task_id: str,
        request: UpdateTaskStatusRequest,
        user: dict[str, Any],
    ) -> TaskResponse:
        """Move a task to a different status column.

        Args:
            task_id: Task ID.
            request: Status update request.
            user: Authenticated user claims.

        Returns:
            Updated task response.

        Raises:
            NotFoundError: If task doesn't exist.
            ForbiddenError: If user is not a team member.
        """
        task = self.task_repo.get_task(task_id)
        if not task:
            raise NotFoundError("Task not found")

        user_id: str = user.get("uid", "")
        if not self.membership_repo.is_member(task.team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        self.task_repo.update_status(task_id, request.status)

        return TaskResponse(
            id=task_id,
            team_id=task.team_id,
            title=task.title,
            description=task.description,
            status=request.status,
            owner_id=task.owner_id,
            owner_name=task.owner_name,
            due_date=task.due_date,
            linked_update_id=task.linked_update_id,
            created_by=task.created_by,
            created_at=task.created_at,
            updated_at=utc_now(),
        )

    def list_tasks(self, team_id: str, user_id: str) -> dict[str, list[TaskResponse]]:
        """List all tasks for a team grouped by status.

        Args:
            team_id: Team ID.
            user_id: Requesting user ID.

        Returns:
            Dictionary mapping status to list of tasks.

        Raises:
            ForbiddenError: If user is not a team member.
        """
        if not self.membership_repo.is_member(team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        all_tasks = self.task_repo.list_team_tasks(team_id)

        grouped: dict[str, list[TaskResponse]] = {
            status.value: [] for status in TaskStatus
        }

        for task in all_tasks:
            response = TaskResponse(
                id=task.id,
                team_id=task.team_id,
                title=task.title,
                description=task.description,
                status=task.status,
                owner_id=task.owner_id,
                owner_name=task.owner_name,
                due_date=task.due_date,
                linked_update_id=task.linked_update_id,
                created_by=task.created_by,
                created_at=task.created_at,
                updated_at=task.updated_at,
            )
            grouped[task.status.value].append(response)

        return grouped
