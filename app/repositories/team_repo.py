"""Team and membership repositories for Firestore access."""

from __future__ import annotations

from typing import Any

from app.constants import COLLECTION_MEMBERSHIPS, COLLECTION_TEAMS
from app.models.documents import MembershipDocument, TeamDocument
from app.repositories.base import BaseRepository


class TeamRepository(BaseRepository):
    """Repository for team document operations."""

    def __init__(self, project_id: str = "") -> None:
        """Initialize team repository.

        Args:
            project_id: GCP project ID.
        """
        super().__init__(COLLECTION_TEAMS, project_id)

    def create_team(self, team: TeamDocument) -> str:
        """Create a new team.

        Args:
            team: Team document data.

        Returns:
            The generated team ID.
        """
        data = team.model_dump()
        data.pop("id", None)
        return self.create(data)

    def get_team(self, team_id: str) -> TeamDocument | None:
        """Get a team by ID.

        Args:
            team_id: Team document ID.

        Returns:
            TeamDocument or None.
        """
        data = self.get(team_id)
        if not data:
            return None
        return TeamDocument(**data)

    def list_teams_for_user(self, user_id: str) -> list[TeamDocument]:
        """List all teams a user belongs to.

        Args:
            user_id: User UID.

        Returns:
            List of teams.
        """
        membership_repo = MembershipRepository()
        memberships = membership_repo.get_user_memberships(user_id)
        team_ids = [m.team_id for m in memberships]

        teams: list[TeamDocument] = []
        for team_id in team_ids:
            team = self.get_team(team_id)
            if team:
                teams.append(team)
        return teams


class MembershipRepository(BaseRepository):
    """Repository for team membership operations."""

    def __init__(self, project_id: str = "") -> None:
        """Initialize membership repository.

        Args:
            project_id: GCP project ID.
        """
        super().__init__(COLLECTION_MEMBERSHIPS, project_id)

    def add_member(self, membership: MembershipDocument) -> str:
        """Add a member to a team.

        Args:
            membership: Membership document data.

        Returns:
            Membership document ID.
        """
        data = membership.model_dump()
        data.pop("id", None)
        return self.create(data)

    def get_team_members(self, team_id: str) -> list[MembershipDocument]:
        """Get all members of a team.

        Args:
            team_id: Team ID.

        Returns:
            List of membership documents.
        """
        results = self.query(
            filters=[("team_id", "==", team_id)],
            limit=100,
        )
        return [MembershipDocument(**r) for r in results]

    def get_user_memberships(self, user_id: str) -> list[MembershipDocument]:
        """Get all team memberships for a user.

        Args:
            user_id: User UID.

        Returns:
            List of membership documents.
        """
        results = self.query(
            filters=[("user_id", "==", user_id)],
            limit=100,
        )
        return [MembershipDocument(**r) for r in results]

    def get_membership(self, team_id: str, user_id: str) -> MembershipDocument | None:
        """Check if a user is a member of a team.

        Args:
            team_id: Team ID.
            user_id: User UID.

        Returns:
            MembershipDocument or None.
        """
        results = self.query(
            filters=[
                ("team_id", "==", team_id),
                ("user_id", "==", user_id),
            ],
            limit=1,
        )
        if not results:
            return None
        return MembershipDocument(**results[0])

    def is_member(self, team_id: str, user_id: str) -> bool:
        """Check if a user is a member of a team.

        Args:
            team_id: Team ID.
            user_id: User UID.

        Returns:
            True if the user is a team member.
        """
        return self.get_membership(team_id, user_id) is not None

    def is_admin(self, team_id: str, user_id: str) -> bool:
        """Check if a user is an admin of a team.

        Args:
            team_id: Team ID.
            user_id: User UID.

        Returns:
            True if the user is a team admin.
        """
        membership = self.get_membership(team_id, user_id)
        if not membership:
            return False
        return membership.role == "admin"

    def remove_member(self, team_id: str, user_id: str) -> bool:
        """Remove a member from a team.

        Args:
            team_id: Team ID.
            user_id: User UID.

        Returns:
            True if the member was removed.
        """
        results: list[dict[str, Any]] = self.query(
            filters=[
                ("team_id", "==", team_id),
                ("user_id", "==", user_id),
            ],
            limit=1,
        )
        if not results:
            return False
        self.delete(results[0]["id"])
        return True
