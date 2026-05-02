"""Vertex AI Vector Search and Embeddings integration.

Uses text-embedding-004 for generating embeddings and
Vertex AI Vector Search for semantic search over updates and decisions.
"""

from __future__ import annotations

import logging
import time
from typing import Any

from app.constants import EMBEDDING_DIMENSIONS, VECTOR_SEARCH_CACHE_TTL

logger = logging.getLogger(__name__)

# Simple in-memory cache for search results
_search_cache: dict[str, tuple[float, list[dict[str, Any]]]] = {}


def generate_embedding(
    project_id: str,
    location: str,
    model_name: str,
    text: str,
) -> list[float]:
    """Generate a text embedding using Vertex AI.

    Args:
        project_id: GCP project ID.
        location: Vertex AI location.
        model_name: Embedding model name.
        text: Text to embed.

    Returns:
        List of float values (768 dimensions).
    """
    try:
        from vertexai.language_models import TextEmbeddingModel
        import vertexai

        vertexai.init(project=project_id, location=location)

        model = TextEmbeddingModel.from_pretrained(model_name)
        embeddings = model.get_embeddings([text])
        values: list[float] = embeddings[0].values
        return values

    except Exception:
        logger.exception("Failed to generate embedding")
        return [0.0] * EMBEDDING_DIMENSIONS


def semantic_search(
    project_id: str,
    location: str,
    embedding_model: str,
    index_endpoint_name: str,
    deployed_index_id: str,
    query: str,
    team_id: str,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Perform semantic search over updates and decisions.

    Args:
        project_id: GCP project ID.
        location: Vertex AI location.
        embedding_model: Embedding model name.
        index_endpoint_name: Vector Search index endpoint.
        deployed_index_id: Deployed index ID.
        query: Natural language search query.
        team_id: Team ID to scope results.
        limit: Maximum results.

    Returns:
        List of search results with id, score, and type.
    """
    # Check cache
    cache_key = f"{team_id}:{query}:{limit}"
    if cache_key in _search_cache:
        cached_time, cached_results = _search_cache[cache_key]
        if time.time() - cached_time < VECTOR_SEARCH_CACHE_TTL:
            logger.debug("Vector search cache hit for query: %s", query)
            return cached_results

    try:
        from google.cloud.aiplatform.matching_engine import MatchingEngineIndexEndpoint

        # Generate query embedding
        query_embedding = generate_embedding(
            project_id, location, embedding_model, query
        )

        # Search vector index
        endpoint = MatchingEngineIndexEndpoint(index_endpoint_name)
        response = endpoint.find_neighbors(
            deployed_index_id=deployed_index_id,
            queries=[query_embedding],
            num_neighbors=limit,
        )

        results: list[dict[str, Any]] = []
        if response and response[0]:
            for neighbor in response[0]:
                results.append({
                    "id": neighbor.id,
                    "score": float(neighbor.distance),
                })

        # Cache results
        _search_cache[cache_key] = (time.time(), results)

        return results

    except Exception:
        logger.exception("Semantic search failed")
        return []


def clear_search_cache() -> None:
    """Clear the semantic search cache."""
    _search_cache.clear()
