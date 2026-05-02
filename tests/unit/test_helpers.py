"""Unit tests for utility helpers."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from app.utils.helpers import (
    extract_mentions,
    format_relative_time,
    sanitize_filename,
    truncate_text,
    validate_file_extension,
    validate_file_size,
)


class TestValidateFileExtension:
    """Tests for validate_file_extension."""

    def test_allowed_extensions(self) -> None:
        """Test that allowed extensions pass validation."""
        assert validate_file_extension("document.pdf") is True
        assert validate_file_extension("image.png") is True
        assert validate_file_extension("photo.jpg") is True
        assert validate_file_extension("data.csv") is True

    def test_disallowed_extensions(self) -> None:
        """Test that disallowed extensions fail validation."""
        assert validate_file_extension("script.exe") is False
        assert validate_file_extension("binary.bin") is False
        assert validate_file_extension("archive.zip") is False

    def test_case_insensitive(self) -> None:
        """Test that validation is case-insensitive."""
        assert validate_file_extension("DOC.PDF") is True
        assert validate_file_extension("Image.PNG") is True


class TestValidateFileSize:
    """Tests for validate_file_size."""

    def test_valid_size(self) -> None:
        """Test valid file sizes."""
        assert validate_file_size(1024) is True
        assert validate_file_size(10 * 1024 * 1024) is True

    def test_oversized(self) -> None:
        """Test oversized files are rejected."""
        assert validate_file_size(11 * 1024 * 1024) is False

    def test_zero_size(self) -> None:
        """Test zero-size files are rejected."""
        assert validate_file_size(0) is False


class TestSanitizeFilename:
    """Tests for sanitize_filename."""

    def test_clean_filename(self) -> None:
        """Test that clean filenames pass through."""
        assert sanitize_filename("document.pdf") == "document.pdf"

    def test_removes_path_separators(self) -> None:
        """Test removal of path components."""
        assert sanitize_filename("/etc/passwd") == "passwd"
        assert sanitize_filename("..\\..\\secret.txt") == "secret.txt"

    def test_replaces_special_chars(self) -> None:
        """Test that special characters are replaced."""
        result = sanitize_filename("my file (1).pdf")
        assert " " not in result or "_" in result


class TestTruncateText:
    """Tests for truncate_text."""

    def test_short_text(self) -> None:
        """Test that short text is not truncated."""
        assert truncate_text("hello", 200) == "hello"

    def test_long_text(self) -> None:
        """Test that long text is truncated with ellipsis."""
        long = "a" * 300
        result = truncate_text(long, 200)
        assert len(result) == 200
        assert result.endswith("...")


class TestExtractMentions:
    """Tests for extract_mentions."""

    def test_email_mentions(self) -> None:
        """Test extraction of email mentions."""
        text = "Hey @john@example.com please review"
        mentions = extract_mentions(text)
        assert "john@example.com" in mentions

    def test_username_mentions(self) -> None:
        """Test extraction of username mentions."""
        text = "Thanks @alice and @bob"
        mentions = extract_mentions(text)
        assert "alice" in mentions
        assert "bob" in mentions

    def test_no_mentions(self) -> None:
        """Test text with no mentions."""
        assert extract_mentions("no mentions here") == []


class TestFormatRelativeTime:
    """Tests for format_relative_time."""

    def test_just_now(self) -> None:
        """Test that recent times show 'just now'."""
        now = datetime.now(tz=timezone.utc)
        assert format_relative_time(now) == "just now"

    def test_naive_datetime(self) -> None:
        """Test that naive datetimes are handled."""
        dt = datetime(2020, 1, 1)
        result = format_relative_time(dt)
        assert "Jan 01, 2020" in result or "ago" in result
