"""Semantic search routes."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, g, jsonify, request

from app.config import get_settings
from app.middleware.auth import require_auth
from app.models.schemas import SearchRequest, SearchResponse, SearchResultItem

search_bp = Blueprint("search_bp", __name__)


@search_bp.route("/<team_id>", methods=["POST"])
@require_auth
def search(team_id: str) -> Any:
    """Perform semantic search over team updates and decisions.

    Args:
        team_id: Team ID.

    Returns:
        JSON search results.
    """
    data = request.get_json(silent=True) or {}
    req = SearchRequest(**data)
    settings = get_settings()

    from app.integrations.vector_search import semantic_search

    raw_results = semantic_search(
        project_id=settings.gcp_project_id,
        location=settings.vertex_ai_location,
        embedding_model=settings.embedding_model,
        index_endpoint_name=settings.vector_search_index_endpoint,
        deployed_index_id=settings.vector_search_deployed_index_id,
        query=req.query,
        team_id=team_id,
        limit=req.limit,
    )

    results = [
        SearchResultItem(
            id=r["id"], type=r.get("type", "unknown"),
            title=r.get("title", ""), snippet=r.get("snippet", ""),
            score=r.get("score", 0.0),
            created_at=r.get("created_at", "2024-01-01T00:00:00"),
        )
        for r in raw_results
    ]

    response = SearchResponse(query=req.query, results=results, total=len(results))
    return jsonify(response.model_dump(mode="json"))
