"""Common helper utilities.

Provides shared functions for date handling, pagination,
file validation, and text processing.
"""

from __future__ import annotations

import os
import re
from datetime import datetime, timedelta, timezone

from app.constants import ALLOWED_FILE_EXTENSIONS, MAX_FILE_SIZE_BYTES, MAX_FILENAME_LENGTH


def utc_now() -> datetime:
    """Get the current UTC datetime.

    Returns:
        Current datetime in UTC.
    """
    return datetime.now(tz=timezone.utc)


def hours_ago(hours: int) -> datetime:
    """Get a datetime N hours in the past.

    Args:
        hours: Number of hours to go back.

    Returns:
        Datetime N hours ago.
    """
    return utc_now() - timedelta(hours=hours)


def days_ago(days: int) -> datetime:
    """Get a datetime N days in the past.

    Args:
        days: Number of days to go back.

    Returns:
        Datetime N days ago.
    """
    return utc_now() - timedelta(days=days)


def validate_file_extension(filename: str) -> bool:
    """Check if a filename has an allowed extension.

    Args:
        filename: The filename to check.

    Returns:
        True if the extension is allowed.
    """
    _, ext = os.path.splitext(filename.lower())
    return ext in ALLOWED_FILE_EXTENSIONS


def validate_file_size(size_bytes: int) -> bool:
    """Check if a file size is within the allowed limit.

    Args:
        size_bytes: File size in bytes.

    Returns:
        True if the size is within limits.
    """
    return 0 < size_bytes <= MAX_FILE_SIZE_BYTES


def sanitize_filename(filename: str) -> str:
    """Sanitize a filename for safe storage.

    Args:
        filename: Original filename.

    Returns:
        Sanitized filename.
    """
    # Remove path separators
    name = os.path.basename(filename)
    # Remove non-alphanumeric characters except dots, dashes, underscores
    name = re.sub(r"[^\w.\-]", "_", name)
    # Truncate
    if len(name) > MAX_FILENAME_LENGTH:
        base, ext = os.path.splitext(name)
        name = base[: MAX_FILENAME_LENGTH - len(ext)] + ext
    return name


def truncate_text(text: str, max_length: int = 200) -> str:
    """Truncate text to a maximum length with ellipsis.

    Args:
        text: Input text.
        max_length: Maximum length.

    Returns:
        Truncated text.
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."


def extract_mentions(text: str) -> list[str]:
    """Extract @mentions from text.

    Args:
        text: Input text containing @mentions.

    Returns:
        List of mentioned usernames/emails.
    """
    pattern = r"@([\w.+-]+@[\w-]+\.[\w.-]+|\w+)"
    return re.findall(pattern, text)


def format_relative_time(dt: datetime) -> str:
    """Format a datetime as a human-readable relative time.

    Args:
        dt: The datetime to format.

    Returns:
        Human-readable relative time string.
    """
    now = utc_now()
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    diff = now - dt
    seconds = int(diff.total_seconds())

    if seconds < 60:
        return "just now"
    if seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}m ago"
    if seconds < 86400:
        hours = seconds // 3600
        return f"{hours}h ago"
    days = seconds // 86400
    if days < 7:
        return f"{days}d ago"
    if days < 30:
        weeks = days // 7
        return f"{weeks}w ago"
    return dt.strftime("%b %d, %Y")
