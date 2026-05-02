"""Integration tests for the API routes.

Mocks external services (Firestore, Gemini, Vector Search) to test route handlers.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import MagicMock, patch

from flask.testing import FlaskClient

from app.constants import TaskStatus
from app.models.documents import TaskDocument, TeamDocument, UpdateDocument


class TestTeamRoutes:
    """Integration tests for team routes."""

    @patch("app.services.team_service.TeamRepository")
    @patch("app.services.team_service.MembershipRepository")
    def test_create_team(
        self,
        mock_membership_repo: MagicMock,
        mock_team_repo: MagicMock,
        client: FlaskClient,
        auth_headers: dict[str, str],
        mock_user: dict[str, Any],
    ) -> None:
        """Test creating a team."""
        with patch("app.middleware.auth.get_current_user", return_value=mock_user):
            mock_team_repo_instance = mock_team_repo.return_value
            mock_team_repo_instance.create_team.return_value = "team-123"

            mock_membership_repo_instance = mock_membership_repo.return_value

            response = client.post(
                "/api/teams",
                json={"name": "Engineering", "description": "Backend team"},
                headers=auth_headers,
            )

            assert response.status_code == 201
            data = response.get_json()
            assert data["id"] == "team-123"
            assert data["name"] == "Engineering"

            mock_team_repo_instance.create_team.assert_called_once()
            mock_membership_repo_instance.add_member.assert_called_once()

    @patch("app.services.team_service.TeamRepository")
    @patch("app.services.team_service.MembershipRepository")
    def test_list_teams(
        self,
        mock_membership_repo: MagicMock,
        mock_team_repo: MagicMock,
        client: FlaskClient,
        auth_headers: dict[str, str],
        mock_user: dict[str, Any],
    ) -> None:
        """Test listing teams."""
        with patch("app.middleware.auth.get_current_user", return_value=mock_user):
            mock_team_repo_instance = mock_team_repo.return_value
            mock_team_repo_instance.list_teams_for_user.return_value = [
                TeamDocument(id="t1", name="Team A"),
                TeamDocument(id="t2", name="Team B"),
            ]

            mock_membership_repo_instance = mock_membership_repo.return_value
            mock_membership_repo_instance.get_team_members.return_value = [MagicMock()]

            response = client.get("/api/teams", headers=auth_headers)

            assert response.status_code == 200
            data = response.get_json()
            assert len(data) == 2
            assert data[0]["name"] == "Team A"


class TestUpdateRoutes:
    """Integration tests for update routes."""

    @patch("app.services.update_service.UpdateRepository")
    @patch("app.services.update_service.MembershipRepository")
    @patch("app.services.update_service.get_settings")
    def test_create_update(
        self,
        mock_settings: MagicMock,
        mock_membership_repo: MagicMock,
        mock_update_repo: MagicMock,
        client: FlaskClient,
        auth_headers: dict[str, str],
        mock_user: dict[str, Any],
    ) -> None:
        """Test creating an update."""
        with patch("app.middleware.auth.get_current_user", return_value=mock_user):
            mock_settings_instance = MagicMock()
            mock_settings_instance.dlp_enabled = False
            mock_settings_instance.gcp_project_id = ""
            mock_settings.return_value = mock_settings_instance

            mock_membership_repo_instance = mock_membership_repo.return_value
            mock_membership_repo_instance.is_member.return_value = True

            mock_update_repo_instance = mock_update_repo.return_value
            mock_update_repo_instance.create_update.return_value = "update-123"

            response = client.post(
                "/api/updates/team-123",
                json={"yesterday": "Fixed bug", "today": "Code review", "blockers": "None"},
                headers=auth_headers,
            )

            assert response.status_code == 201
            data = response.get_json()
            assert data["id"] == "update-123"
            assert data["yesterday"] == "Fixed bug"


class TestTaskRoutes:
    """Integration tests for task routes."""

    @patch("app.services.task_service.TaskRepository")
    @patch("app.services.task_service.MembershipRepository")
    def test_create_task(
        self,
        mock_membership_repo: MagicMock,
        mock_task_repo: MagicMock,
        client: FlaskClient,
        auth_headers: dict[str, str],
        mock_user: dict[str, Any],
    ) -> None:
        """Test creating a task."""
        with patch("app.middleware.auth.get_current_user", return_value=mock_user):
            mock_membership_repo_instance = mock_membership_repo.return_value
            mock_membership_repo_instance.is_member.return_value = True

            mock_task_repo_instance = mock_task_repo.return_value
            mock_task_repo_instance.create_task.return_value = "task-123"

            response = client.post(
                "/api/tasks/team-123",
                json={"title": "New API endpoint", "description": "Implement /api/test"},
                headers=auth_headers,
            )

            assert response.status_code == 201
            data = response.get_json()
            assert data["id"] == "task-123"
            assert data["title"] == "New API endpoint"
            assert data["status"] == "todo"

    @patch("app.services.task_service.TaskRepository")
    @patch("app.services.task_service.MembershipRepository")
    def test_update_task_status(
        self,
        mock_membership_repo: MagicMock,
        mock_task_repo: MagicMock,
        client: FlaskClient,
        auth_headers: dict[str, str],
        mock_user: dict[str, Any],
    ) -> None:
        """Test updating a task's status."""
        with patch("app.middleware.auth.get_current_user", return_value=mock_user):
            mock_task = TaskDocument(team_id="team-123", title="Test", status=TaskStatus.TODO)

            mock_task_repo_instance = mock_task_repo.return_value
            mock_task_repo_instance.get_task.return_value = mock_task

            mock_membership_repo_instance = mock_membership_repo.return_value
            mock_membership_repo_instance.is_member.return_value = True

            response = client.patch(
                "/api/tasks/task-123/status",
                json={"status": "in_progress"},
                headers=auth_headers,
            )

            assert response.status_code == 200
            data = response.get_json()
            assert data["status"] == "in_progress"
            mock_task_repo_instance.update_status.assert_called_once_with("task-123", TaskStatus.IN_PROGRESS)
