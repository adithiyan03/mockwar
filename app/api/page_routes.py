"""Server-rendered page routes — Jinja2 templates."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, redirect, render_template, url_for

from app.middleware.auth import get_current_user, require_auth
from app.services.team_service import TeamService

page_bp = Blueprint("page_bp", __name__)


@page_bp.route("/")
def index() -> Any:
    """Landing page or redirect to dashboard if authenticated.

    Returns:
        Rendered template or redirect.
    """
    user = get_current_user()
    if user:
        return redirect(url_for("page_bp.dashboard_page"))
    return render_template("landing.html")


@page_bp.route("/login")
def login_page() -> Any:
    """Login page.

    Returns:
        Rendered login template.
    """
    user = get_current_user()
    if user:
        return redirect(url_for("page_bp.dashboard_page"))
    return render_template("login.html")


@page_bp.route("/signup")
def signup_page() -> Any:
    """Signup page.

    Returns:
        Rendered signup template.
    """
    return render_template("signup.html")


@page_bp.route("/dashboard")
@require_auth
def dashboard_page() -> Any:
    """Main dashboard page.

    Returns:
        Rendered dashboard template.
    """
    service = TeamService()
    teams = service.list_user_teams(g.user.get("uid", ""))
    return render_template("dashboard.html", user=g.user, teams=teams)


@page_bp.route("/team/<team_id>")
@require_auth
def team_page(team_id: str) -> Any:
    """Team detail page.

    Args:
        team_id: Team ID.

    Returns:
        Rendered team template.
    """
    service = TeamService()
    team = service.get_team(team_id, g.user.get("uid", ""))
    return render_template("team.html", user=g.user, team=team)


@page_bp.route("/team/<team_id>/tasks")
@require_auth
def tasks_page(team_id: str) -> Any:
    """Task board page.

    Args:
        team_id: Team ID.

    Returns:
        Rendered task board template.
    """
    return render_template("tasks.html", user=g.user, team_id=team_id)


@page_bp.route("/team/<team_id>/decisions")
@require_auth
def decisions_page(team_id: str) -> Any:
    """Decisions log page.

    Args:
        team_id: Team ID.

    Returns:
        Rendered decisions template.
    """
    return render_template("decisions.html", user=g.user, team_id=team_id)


@page_bp.route("/team/<team_id>/digest")
@require_auth
def digest_page(team_id: str) -> Any:
    """AI digest page.

    Args:
        team_id: Team ID.

    Returns:
        Rendered digest template.
    """
    return render_template("digest.html", user=g.user, team_id=team_id)


@page_bp.route("/team/<team_id>/search")
@require_auth
def search_page(team_id: str) -> Any:
    """Semantic search page.

    Args:
        team_id: Team ID.

    Returns:
        Rendered search template.
    """
    return render_template("search.html", user=g.user, team_id=team_id)


@page_bp.route("/team/<team_id>/analytics")
@require_auth
def analytics_page(team_id: str) -> Any:
    """Analytics dashboard page.

    Args:
        team_id: Team ID.

    Returns:
        Rendered analytics template.
    """
    return render_template("analytics.html", user=g.user, team_id=team_id)
