"""Authentication routes — login, signup, session management."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify, make_response, request

from app.extensions import csrf, limiter
from app.middleware.auth import (
    create_session_cookie,
    get_current_user,
    require_auth,
    verify_token,
)
from app.models.documents import UserDocument
from app.models.schemas import AuthUserResponse, TokenExchangeRequest
from app.repositories.user_repo import UserRepository
from app.utils.helpers import utc_now

auth_bp = Blueprint("auth_bp", __name__)


@auth_bp.route("/session", methods=["POST"])
@csrf.exempt
@limiter.limit("10/minute")
def create_session() -> Any:
    """Exchange a Firebase ID token for a session cookie.

    Returns:
        JSON response with user info and sets session cookie.
    """
    data = request.get_json(silent=True) or {}
    req = TokenExchangeRequest(**data)

    claims = verify_token(req.id_token)
    if not claims:
        return jsonify({"error": "Invalid token"}), 401

    cookie = create_session_cookie(req.id_token)
    if not cookie:
        return jsonify({"error": "Failed to create session"}), 500

    # Upsert user in Firestore
    user_repo = UserRepository()
    user = UserDocument(
        uid=claims.get("uid", ""),
        email=claims.get("email", ""),
        display_name=claims.get("name", ""),
        photo_url=claims.get("picture", ""),
        updated_at=utc_now(),
    )
    user_repo.create_or_update(user)

    response = make_response(jsonify({
        "uid": user.uid,
        "email": user.email,
        "display_name": user.display_name,
    }))

    response.set_cookie(
        "session", cookie,
        httponly=True, secure=True, samesite="Lax",
        max_age=432000,
    )
    return response


@auth_bp.route("/session", methods=["DELETE"])
def delete_session() -> Any:
    """Sign out — clear the session cookie.

    Returns:
        JSON response confirming sign out.
    """
    response = make_response(jsonify({"status": "signed_out"}))
    response.delete_cookie("session")
    return response


@auth_bp.route("/me", methods=["GET"])
@require_auth
def get_me() -> Any:
    """Get the current authenticated user's info.

    Returns:
        JSON response with user details.
    """
    user = g.user
    return jsonify(AuthUserResponse(
        uid=user.get("uid", ""),
        email=user.get("email", ""),
        display_name=user.get("name", ""),
        photo_url=user.get("picture", ""),
    ).model_dump())
