"""Unit tests for Pydantic models."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.constants import TaskStatus, TeamRole
from app.models.documents import (
    DecisionDocument,
    MembershipDocument,
    TaskDocument,
    TeamDocument,
    UpdateDocument,
    UserDocument,
)
from app.models.schemas import (
    CreateTaskRequest,
    CreateTeamRequest,
    CreateUpdateRequest,
    SearchRequest,
    TokenExchangeRequest,
)


class TestUserDocument:
    """Tests for UserDocument model."""

    def test_valid_user(self) -> None:
        """Test creating a valid user document."""
        user = UserDocument(uid="abc123", email="test@example.com")
        assert user.uid == "abc123"
        assert user.email == "test@example.com"
        assert user.display_name == ""

    def test_with_display_name(self) -> None:
        """Test user with display name."""
        user = UserDocument(uid="abc", email="a@b.com", display_name="Test")
        assert user.display_name == "Test"


class TestTeamDocument:
    """Tests for TeamDocument model."""

    def test_valid_team(self) -> None:
        """Test creating a valid team."""
        team = TeamDocument(name="Engineering")
        assert team.name == "Engineering"
        assert team.digest_hour == 9

    def test_digest_hour_bounds(self) -> None:
        """Test digest hour validation."""
        with pytest.raises(ValidationError):
            TeamDocument(name="Test", digest_hour=25)


class TestTaskDocument:
    """Tests for TaskDocument model."""

    def test_default_status(self) -> None:
        """Test default task status."""
        task = TaskDocument(team_id="t1", title="Fix bug")
        assert task.status == TaskStatus.TODO

    def test_all_statuses(self) -> None:
        """Test all task statuses."""
        for status in TaskStatus:
            task = TaskDocument(team_id="t1", title="Test", status=status)
            assert task.status == status


class TestCreateTeamRequest:
    """Tests for CreateTeamRequest schema."""

    def test_valid_request(self) -> None:
        """Test valid team creation request."""
        req = CreateTeamRequest(name="My Team")
        assert req.name == "My Team"

    def test_empty_name_rejected(self) -> None:
        """Test that empty name is rejected."""
        with pytest.raises(ValidationError):
            CreateTeamRequest(name="")

    def test_long_name_rejected(self) -> None:
        """Test that overly long name is rejected."""
        with pytest.raises(ValidationError):
            CreateTeamRequest(name="x" * 101)


class TestCreateUpdateRequest:
    """Tests for CreateUpdateRequest schema."""

    def test_strips_whitespace(self) -> None:
        """Test that whitespace is stripped."""
        req = CreateUpdateRequest(yesterday="  did stuff  ", today="  more stuff  ")
        assert req.yesterday == "did stuff"
        assert req.today == "more stuff"


class TestCreateTaskRequest:
    """Tests for CreateTaskRequest schema."""

    def test_valid_task(self) -> None:
        """Test valid task creation."""
        req = CreateTaskRequest(title="Fix bug")
        assert req.title == "Fix bug"
        assert req.status == TaskStatus.TODO

    def test_empty_title_rejected(self) -> None:
        """Test that empty title is rejected."""
        with pytest.raises(ValidationError):
            CreateTaskRequest(title="")


class TestSearchRequest:
    """Tests for SearchRequest schema."""

    def test_valid_search(self) -> None:
        """Test valid search request."""
        req = SearchRequest(query="pricing decisions")
        assert req.query == "pricing decisions"
        assert req.limit == 10

    def test_empty_query_rejected(self) -> None:
        """Test that empty query is rejected."""
        with pytest.raises(ValidationError):
            SearchRequest(query="")

    def test_limit_bounds(self) -> None:
        """Test limit bounds."""
        with pytest.raises(ValidationError):
            SearchRequest(query="test", limit=0)
        with pytest.raises(ValidationError):
            SearchRequest(query="test", limit=51)


class TestTokenExchangeRequest:
    """Tests for TokenExchangeRequest schema."""

    def test_valid_token(self) -> None:
        """Test valid token."""
        req = TokenExchangeRequest(id_token="abc123")
        assert req.id_token == "abc123"

    def test_empty_token_rejected(self) -> None:
        """Test empty token rejected."""
        with pytest.raises(ValidationError):
            TokenExchangeRequest(id_token="")
