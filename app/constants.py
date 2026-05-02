"""Application constants — no magic strings or numbers."""

from __future__ import annotations

from enum import StrEnum


class TaskStatus(StrEnum):
    """Kanban board task statuses."""

    TODO = "todo"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    DONE = "done"


class TeamRole(StrEnum):
    """Team membership roles."""

    ADMIN = "admin"
    MEMBER = "member"


class NotificationType(StrEnum):
    """Notification event types."""

    MENTION = "mention"
    ASSIGNMENT = "assignment"
    DIGEST_READY = "digest_ready"
    INVITE = "invite"
    TASK_UPDATE = "task_update"


# Firestore collection names
COLLECTION_USERS = "users"
COLLECTION_TEAMS = "teams"
COLLECTION_MEMBERSHIPS = "memberships"
COLLECTION_UPDATES = "updates"
COLLECTION_TASKS = "tasks"
COLLECTION_DECISIONS = "decisions"
COLLECTION_DIGESTS = "digests"
COLLECTION_NOTIFICATIONS = "notifications"
COLLECTION_EMBEDDINGS = "embeddings"

# File upload constraints
ALLOWED_FILE_EXTENSIONS = frozenset({
    ".png", ".jpg", ".jpeg", ".gif", ".webp",
    ".pdf", ".docx", ".doc", ".xlsx", ".xls",
    ".txt", ".md", ".csv",
})
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB
MAX_FILENAME_LENGTH = 255

# Pagination
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Gemini
DIGEST_TEMPERATURE = 0.3
SUGGESTION_TEMPERATURE = 0.7
EMBEDDING_DIMENSIONS = 768

# Cache TTLs (seconds)
VECTOR_SEARCH_CACHE_TTL = 300  # 5 minutes
DIGEST_CACHE_TTL = 3600  # 1 hour

# Rate limits
RATE_LIMIT_GEMINI = "20/minute"
RATE_LIMIT_SEARCH = "30/minute"
