"""Team service — business logic for team management."""

from __future__ import annotations

import logging
from typing import Any

from app.constants import TeamRole
from app.middleware.error_handler import AppError, ConflictError, ForbiddenError, NotFoundError
from app.models.documents import MembershipDocument, TeamDocument, UserDocument
from app.models.schemas import CreateTeamRequest, TeamResponse
from app.repositories.team_repo import MembershipRepository, TeamRepository
from app.repositories.user_repo import UserRepository
from app.utils.helpers import utc_now

logger = logging.getLogger(__name__)


class TeamService:
    """Service for team management operations.

    Attributes:
        team_repo: Team repository instance.
        membership_repo: Membership repository instance.
        user_repo: User repository instance.
    """

    def __init__(self) -> None:
        """Initialize team service with repositories."""
        self.team_repo = TeamRepository()
        self.membership_repo = MembershipRepository()
        self.user_repo = UserRepository()

    def create_team(self, request: CreateTeamRequest, user: dict[str, Any]) -> TeamResponse:
        """Create a new team and add creator as admin.

        Args:
            request: Team creation request.
            user: Authenticated user claims.

        Returns:
            Created team response.

        Raises:
            AppError: If team creation fails.
        """
        user_id: str = user.get("uid", "")

        team = TeamDocument(
            name=request.name,
            description=request.description,
            created_by=user_id,
            digest_hour=request.digest_hour,
            created_at=utc_now(),
            updated_at=utc_now(),
        )

        team_id = self.team_repo.create_team(team)

        # Add creator as admin
        membership = MembershipDocument(
            team_id=team_id,
            user_id=user_id,
            role=TeamRole.ADMIN,
            joined_at=utc_now(),
        )
        self.membership_repo.add_member(membership)

        logger.info("Team created: %s by user %s", team_id, user_id)

        return TeamResponse(
            id=team_id,
            name=request.name,
            description=request.description,
            created_by=user_id,
            digest_hour=request.digest_hour,
            member_count=1,
            created_at=team.created_at,
        )

    def get_team(self, team_id: str, user_id: str) -> TeamResponse:
        """Get team details (must be a member).

        Args:
            team_id: Team ID.
            user_id: Requesting user ID.

        Returns:
            Team response.

        Raises:
            NotFoundError: If team doesn't exist.
            ForbiddenError: If user is not a member.
        """
        team = self.team_repo.get_team(team_id)
        if not team:
            raise NotFoundError("Team not found")

        if not self.membership_repo.is_member(team_id, user_id):
            raise ForbiddenError("Not a member of this team")

        members = self.membership_repo.get_team_members(team_id)

        return TeamResponse(
            id=team_id,
            name=team.name,
            description=team.description,
            created_by=team.created_by,
            digest_hour=team.digest_hour,
            member_count=len(members),
            created_at=team.created_at,
        )

    def list_user_teams(self, user_id: str) -> list[TeamResponse]:
        """List all teams the user belongs to.

        Args:
            user_id: User ID.

        Returns:
            List of team responses.
        """
        teams = self.team_repo.list_teams_for_user(user_id)
        responses: list[TeamResponse] = []

        for team in teams:
            members = self.membership_repo.get_team_members(team.id)
            responses.append(
                TeamResponse(
                    id=team.id,
                    name=team.name,
                    description=team.description,
                    created_by=team.created_by,
                    digest_hour=team.digest_hour,
                    member_count=len(members),
                    created_at=team.created_at,
                )
            )

        return responses

    def invite_member(
        self, team_id: str, email: str, role: TeamRole, inviter_id: str
    ) -> str:
        """Invite a member to a team.

        Args:
            team_id: Team ID.
            email: Email of the user to invite.
            role: Role to assign.
            inviter_id: ID of the inviting user.

        Returns:
            Membership ID.

        Raises:
            NotFoundError: If team doesn't exist.
            ForbiddenError: If inviter is not an admin.
            ConflictError: If user is already a member.
        """
        team = self.team_repo.get_team(team_id)
        if not team:
            raise NotFoundError("Team not found")

        if not self.membership_repo.is_admin(team_id, inviter_id):
            raise ForbiddenError("Only admins can invite members")

        # Find user by email
        user = self.user_repo.get_by_email(email)
        if not user:
            # Create placeholder user
            user = UserDocument(
                uid="",
                email=email,
                display_name=email.split("@")[0],
                created_at=utc_now(),
                updated_at=utc_now(),
            )

        if user.uid and self.membership_repo.is_member(team_id, user.uid):
            raise ConflictError("User is already a team member")

        membership = MembershipDocument(
            team_id=team_id,
            user_id=user.uid or email,
            role=role,
            joined_at=utc_now(),
        )

        membership_id = self.membership_repo.add_member(membership)
        logger.info("Member invited to team %s: %s", team_id, email)
        return membership_id
