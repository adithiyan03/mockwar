"""Firestore document models.

These models represent the shape of data stored in Firestore collections.
All fields are strictly typed for mypy compliance.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.constants import TaskStatus, TeamRole


class UserDocument(BaseModel):
    """User profile stored in Firestore.

    Attributes:
        uid: Firebase Auth UID.
        email: User email address.
        display_name: User display name.
        photo_url: Profile photo URL.
        created_at: Account creation timestamp.
        updated_at: Last update timestamp.
    """

    uid: str
    email: str
    display_name: str = ""
    photo_url: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class TeamDocument(BaseModel):
    """Team stored in Firestore.

    Attributes:
        id: Auto-generated team ID.
        name: Team name.
        description: Team description.
        created_by: UID of the creator.
        digest_hour: Hour (UTC) for daily digest.
        dlp_enabled: Whether DLP scanning is enabled.
        created_at: Creation timestamp.
        updated_at: Last update timestamp.
    """

    id: str = ""
    name: str
    description: str = ""
    created_by: str = ""
    digest_hour: int = Field(default=9, ge=0, le=23)
    dlp_enabled: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class MembershipDocument(BaseModel):
    """Team membership stored in Firestore.

    Attributes:
        id: Auto-generated membership ID.
        team_id: Reference to team.
        user_id: Reference to user.
        role: Member role (admin/member).
        joined_at: When the user joined.
    """

    id: str = ""
    team_id: str
    user_id: str
    role: TeamRole = TeamRole.MEMBER
    joined_at: datetime = Field(default_factory=datetime.utcnow)


class UpdateDocument(BaseModel):
    """Async update stored in Firestore.

    Attributes:
        id: Auto-generated update ID.
        team_id: Reference to team.
        author_id: UID of the author.
        author_name: Display name of the author.
        yesterday: What was done yesterday.
        today: What will be done today.
        blockers: Current blockers.
        attachments: List of Cloud Storage URLs.
        created_at: Creation timestamp.
    """

    id: str = ""
    team_id: str
    author_id: str
    author_name: str = ""
    yesterday: str = ""
    today: str = ""
    blockers: str = ""
    attachments: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class TaskDocument(BaseModel):
    """Task stored in Firestore.

    Attributes:
        id: Auto-generated task ID.
        team_id: Reference to team.
        title: Task title.
        description: Task description.
        status: Current Kanban status.
        owner_id: UID of the assigned owner.
        owner_name: Display name of the owner.
        due_date: Optional due date.
        linked_update_id: Optional linked update.
        created_by: UID of the creator.
        created_at: Creation timestamp.
        updated_at: Last update timestamp.
    """

    id: str = ""
    team_id: str
    title: str
    description: str = ""
    status: TaskStatus = TaskStatus.TODO
    owner_id: str = ""
    owner_name: str = ""
    due_date: datetime | None = None
    linked_update_id: str = ""
    created_by: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class DecisionDocument(BaseModel):
    """Decision log entry stored in Firestore.

    Attributes:
        id: Auto-generated decision ID.
        team_id: Reference to team.
        title: Decision title.
        description: Full decision description.
        decided_by: UID of the decision maker.
        decided_by_name: Display name of the decision maker.
        context: Context and reasoning.
        created_at: When the decision was made.
    """

    id: str = ""
    team_id: str
    title: str
    description: str
    decided_by: str
    decided_by_name: str = ""
    context: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)


class DigestDocument(BaseModel):
    """AI-generated daily digest stored in Firestore.

    Attributes:
        id: Auto-generated digest ID.
        team_id: Reference to team.
        summary: Overall summary text.
        blockers: List of identified blockers.
        decisions_needed: List of decisions required.
        suggested_priorities: List of suggested priorities.
        generated_at: When the digest was generated.
        model_used: Gemini model version used.
    """

    id: str = ""
    team_id: str
    summary: str
    blockers: list[str] = Field(default_factory=list)
    decisions_needed: list[str] = Field(default_factory=list)
    suggested_priorities: list[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    model_used: str = ""


class NotificationDocument(BaseModel):
    """Notification stored in Firestore.

    Attributes:
        id: Auto-generated notification ID.
        user_id: Recipient UID.
        team_id: Related team.
        type: Notification type.
        title: Notification title.
        message: Notification message.
        link: URL to the related resource.
        read: Whether the notification has been read.
        created_at: Creation timestamp.
    """

    id: str = ""
    user_id: str
    team_id: str
    type: str
    title: str
    message: str
    link: str = ""
    read: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
