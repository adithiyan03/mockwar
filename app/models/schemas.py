"""API request and response schemas.

Every API boundary uses a validated Pydantic model.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.constants import TaskStatus, TeamRole


# ── Auth ──────────────────────────────────────────────────────────────
class TokenExchangeRequest(BaseModel):
    """Request to exchange Firebase ID token for session cookie.

    Attributes:
        id_token: Firebase ID token from client-side auth.
    """

    id_token: str = Field(..., min_length=1, max_length=5000)


class AuthUserResponse(BaseModel):
    """Authenticated user information.

    Attributes:
        uid: Firebase Auth UID.
        email: User email address.
        display_name: User display name.
        photo_url: Profile photo URL.
    """

    uid: str
    email: str
    display_name: str
    photo_url: str


# ── Teams ─────────────────────────────────────────────────────────────
class CreateTeamRequest(BaseModel):
    """Request to create a new team.

    Attributes:
        name: Team name.
        description: Team description.
        digest_hour: UTC hour for daily digest.
    """

    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    digest_hour: int = Field(default=9, ge=0, le=23)


class InviteMemberRequest(BaseModel):
    """Request to invite a member to a team.

    Attributes:
        email: Email of the user to invite.
        role: Role to assign.
    """

    email: str = Field(..., min_length=1, max_length=320)
    role: TeamRole = TeamRole.MEMBER


class TeamResponse(BaseModel):
    """Team information response.

    Attributes:
        id: Team ID.
        name: Team name.
        description: Team description.
        created_by: Creator UID.
        digest_hour: UTC hour for daily digest.
        member_count: Number of team members.
        created_at: Creation timestamp.
    """

    id: str
    name: str
    description: str
    created_by: str
    digest_hour: int
    member_count: int = 0
    created_at: datetime


class MemberResponse(BaseModel):
    """Team member information.

    Attributes:
        user_id: User UID.
        email: User email.
        display_name: User display name.
        role: Member role.
        joined_at: Join timestamp.
    """

    user_id: str
    email: str
    display_name: str
    role: TeamRole
    joined_at: datetime


# ── Updates ───────────────────────────────────────────────────────────
class CreateUpdateRequest(BaseModel):
    """Request to post an async update.

    Attributes:
        yesterday: What was done yesterday.
        today: What will be done today.
        blockers: Current blockers.
    """

    yesterday: str = Field(default="", max_length=5000)
    today: str = Field(default="", max_length=5000)
    blockers: str = Field(default="", max_length=5000)

    @field_validator("yesterday", "today", "blockers")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        """Strip leading and trailing whitespace.

        Args:
            v: Input string value.

        Returns:
            Stripped string.
        """
        return v.strip()


class UpdateResponse(BaseModel):
    """Async update response.

    Attributes:
        id: Update ID.
        team_id: Team ID.
        author_id: Author UID.
        author_name: Author display name.
        yesterday: What was done yesterday.
        today: What will be done today.
        blockers: Current blockers.
        attachments: Attachment URLs.
        created_at: Creation timestamp.
    """

    id: str
    team_id: str
    author_id: str
    author_name: str
    yesterday: str
    today: str
    blockers: str
    attachments: list[str]
    created_at: datetime


# ── Tasks ─────────────────────────────────────────────────────────────
class CreateTaskRequest(BaseModel):
    """Request to create a task.

    Attributes:
        title: Task title.
        description: Task description.
        status: Initial status.
        owner_id: Assigned owner UID.
        due_date: Optional due date.
        linked_update_id: Optional linked update.
    """

    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    status: TaskStatus = TaskStatus.TODO
    owner_id: str = Field(default="", max_length=128)
    due_date: datetime | None = None
    linked_update_id: str = Field(default="", max_length=128)


class UpdateTaskStatusRequest(BaseModel):
    """Request to move a task between columns.

    Attributes:
        status: New task status.
    """

    status: TaskStatus


class TaskResponse(BaseModel):
    """Task information response.

    Attributes:
        id: Task ID.
        team_id: Team ID.
        title: Task title.
        description: Task description.
        status: Current status.
        owner_id: Owner UID.
        owner_name: Owner display name.
        due_date: Due date.
        linked_update_id: Linked update ID.
        created_by: Creator UID.
        created_at: Creation timestamp.
        updated_at: Last update timestamp.
    """

    id: str
    team_id: str
    title: str
    description: str
    status: TaskStatus
    owner_id: str
    owner_name: str
    due_date: datetime | None
    linked_update_id: str
    created_by: str
    created_at: datetime
    updated_at: datetime


# ── Decisions ─────────────────────────────────────────────────────────
class CreateDecisionRequest(BaseModel):
    """Request to log a decision.

    Attributes:
        title: Decision title.
        description: What was decided.
        context: Context and reasoning.
    """

    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=5000)
    context: str = Field(default="", max_length=5000)


class DecisionResponse(BaseModel):
    """Decision log entry response.

    Attributes:
        id: Decision ID.
        team_id: Team ID.
        title: Decision title.
        description: What was decided.
        decided_by: Decision maker UID.
        decided_by_name: Decision maker display name.
        context: Context and reasoning.
        created_at: When decided.
    """

    id: str
    team_id: str
    title: str
    description: str
    decided_by: str
    decided_by_name: str
    context: str
    created_at: datetime


# ── Digest ────────────────────────────────────────────────────────────
class DigestResponse(BaseModel):
    """AI-generated digest response.

    Attributes:
        id: Digest ID.
        team_id: Team ID.
        summary: Overall summary.
        blockers: Identified blockers.
        decisions_needed: Decisions required.
        suggested_priorities: Suggested priorities.
        generated_at: Generation timestamp.
        model_used: Gemini model used.
    """

    id: str
    team_id: str
    summary: str
    blockers: list[str]
    decisions_needed: list[str]
    suggested_priorities: list[str]
    generated_at: datetime
    model_used: str


# ── Search ────────────────────────────────────────────────────────────
class SearchRequest(BaseModel):
    """Semantic search request.

    Attributes:
        query: Natural language search query.
        limit: Maximum results to return.
    """

    query: str = Field(..., min_length=1, max_length=500)
    limit: int = Field(default=10, ge=1, le=50)


class SearchResultItem(BaseModel):
    """Single search result.

    Attributes:
        id: Document ID.
        type: Document type (update/decision).
        title: Result title.
        snippet: Relevant text snippet.
        score: Relevance score.
        created_at: Document creation timestamp.
    """

    id: str
    type: str
    title: str
    snippet: str
    score: float
    created_at: datetime


class SearchResponse(BaseModel):
    """Search results response.

    Attributes:
        query: Original query.
        results: List of search results.
        total: Total results found.
    """

    query: str
    results: list[SearchResultItem]
    total: int


# ── Notifications ─────────────────────────────────────────────────────
class NotificationResponse(BaseModel):
    """Notification response.

    Attributes:
        id: Notification ID.
        type: Notification type.
        title: Notification title.
        message: Notification message.
        link: Related URL.
        read: Read status.
        created_at: Creation timestamp.
    """

    id: str
    type: str
    title: str
    message: str
    link: str
    read: bool
    created_at: datetime


# ── Analytics ─────────────────────────────────────────────────────────
class TeamAnalytics(BaseModel):
    """Team analytics dashboard data.

    Attributes:
        team_id: Team ID.
        velocity: Tasks completed per week.
        blocker_frequency: Average blockers per day.
        participation_rate: Percentage of members posting updates.
        avg_response_time_hours: Average time to resolve blockers.
        tasks_by_status: Task count per status.
        updates_last_7_days: Daily update counts.
        top_contributors: Most active team members.
    """

    team_id: str
    velocity: float
    blocker_frequency: float
    participation_rate: float
    avg_response_time_hours: float
    tasks_by_status: dict[str, int]
    updates_last_7_days: list[dict[str, int | str]]
    top_contributors: list[dict[str, str | int]]


# ── Gemini ────────────────────────────────────────────────────────────
class GeminiDigestOutput(BaseModel):
    """Structured output from Gemini digest generation.

    Attributes:
        summary: Overall team summary.
        blockers: Identified blockers.
        decisions_needed: Decisions that need to be made.
        suggested_priorities: Suggested priority actions.
    """

    summary: str
    blockers: list[str]
    decisions_needed: list[str]
    suggested_priorities: list[str]


class GeminiSuggestion(BaseModel):
    """Inline suggestion from Gemini.

    Attributes:
        task_title: Suggested task title.
        task_description: Suggested task description.
        priority: Suggested priority level.
    """

    task_title: str
    task_description: str
    priority: str = "medium"
