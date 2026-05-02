"""Unit tests for constants."""

from __future__ import annotations

from app.constants import (
    ALLOWED_FILE_EXTENSIONS,
    COLLECTION_USERS,
    DEFAULT_PAGE_SIZE,
    DIGEST_TEMPERATURE,
    MAX_FILE_SIZE_BYTES,
    SUGGESTION_TEMPERATURE,
    TaskStatus,
    TeamRole,
)


class TestTaskStatus:
    """Tests for TaskStatus enum."""

    def test_all_statuses_exist(self) -> None:
        """Test that all expected statuses exist."""
        assert TaskStatus.TODO == "todo"
        assert TaskStatus.IN_PROGRESS == "in_progress"
        assert TaskStatus.BLOCKED == "blocked"
        assert TaskStatus.DONE == "done"

    def test_is_str_enum(self) -> None:
        """Test that statuses are string-compatible."""
        assert str(TaskStatus.TODO) == "todo"


class TestTeamRole:
    """Tests for TeamRole enum."""

    def test_roles(self) -> None:
        """Test team roles."""
        assert TeamRole.ADMIN == "admin"
        assert TeamRole.MEMBER == "member"


class TestConstants:
    """Tests for application constants."""

    def test_file_extensions(self) -> None:
        """Test allowed file extensions."""
        assert ".pdf" in ALLOWED_FILE_EXTENSIONS
        assert ".exe" not in ALLOWED_FILE_EXTENSIONS

    def test_max_file_size(self) -> None:
        """Test max file size is 10MB."""
        assert MAX_FILE_SIZE_BYTES == 10 * 1024 * 1024

    def test_temperature_values(self) -> None:
        """Test Gemini temperature values."""
        assert DIGEST_TEMPERATURE == 0.3
        assert SUGGESTION_TEMPERATURE == 0.7

    def test_page_size(self) -> None:
        """Test default page size."""
        assert DEFAULT_PAGE_SIZE == 20

    def test_collection_names(self) -> None:
        """Test collection name constants."""
        assert COLLECTION_USERS == "users"
