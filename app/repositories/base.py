"""Firestore client initialization and base repository.

Provides a singleton Firestore client and a base class with common
CRUD operations that all domain repositories extend.
"""

from __future__ import annotations

import logging
from typing import Any

from google.cloud import firestore

logger = logging.getLogger(__name__)

_db_client: firestore.Client | None = None


def get_firestore_client(project_id: str = "") -> firestore.Client:
    """Get or create the Firestore client singleton.

    Args:
        project_id: GCP project ID. Uses default if empty.

    Returns:
        Firestore client instance.
    """
    global _db_client  # noqa: PLW0603
    if _db_client is None:
        kwargs: dict[str, str] = {}
        if project_id:
            kwargs["project"] = project_id
        _db_client = firestore.Client(**kwargs)
        logger.info("Firestore client initialized")
    return _db_client


class BaseRepository:
    """Base repository with common Firestore operations.

    Attributes:
        collection_name: Name of the Firestore collection.
        db: Firestore client instance.
    """

    def __init__(self, collection_name: str, project_id: str = "") -> None:
        """Initialize the base repository.

        Args:
            collection_name: Firestore collection name.
            project_id: GCP project ID.
        """
        self.collection_name = collection_name
        self.db = get_firestore_client(project_id)

    @property
    def collection(self) -> firestore.CollectionReference:
        """Get the Firestore collection reference.

        Returns:
            Collection reference.
        """
        ref: firestore.CollectionReference = self.db.collection(self.collection_name)
        return ref

    def create(self, data: dict[str, Any], doc_id: str = "") -> str:
        """Create a new document.

        Args:
            data: Document data.
            doc_id: Optional document ID. Auto-generated if empty.

        Returns:
            The document ID.
        """
        if doc_id:
            self.collection.document(doc_id).set(data)
            return doc_id

        _, doc_ref = self.collection.add(data)
        doc_id_result: str = doc_ref.id
        return doc_id_result

    def get(self, doc_id: str) -> dict[str, Any] | None:
        """Get a document by ID.

        Args:
            doc_id: Document ID.

        Returns:
            Document data with 'id' field, or None if not found.
        """
        doc = self.collection.document(doc_id).get()
        if not doc.exists:
            return None
        data = doc.to_dict() or {}
        data["id"] = doc.id
        return data

    def update(self, doc_id: str, data: dict[str, Any]) -> None:
        """Update a document.

        Args:
            doc_id: Document ID.
            data: Fields to update.
        """
        self.collection.document(doc_id).update(data)

    def delete(self, doc_id: str) -> None:
        """Delete a document.

        Args:
            doc_id: Document ID.
        """
        self.collection.document(doc_id).delete()

    def query(
        self,
        filters: list[tuple[str, str, Any]] | None = None,
        order_by: str = "",
        direction: str = "DESCENDING",
        limit: int = 20,
        start_after: Any = None,
    ) -> list[dict[str, Any]]:
        """Query documents with filters and pagination.

        Args:
            filters: List of (field, operator, value) tuples.
            order_by: Field to order by.
            direction: Sort direction (ASCENDING/DESCENDING).
            limit: Maximum documents to return.
            start_after: Cursor for pagination.

        Returns:
            List of document dicts with 'id' field.
        """
        query_ref: Any = self.collection

        if filters:
            for field, op, value in filters:
                query_ref = query_ref.where(field, op, value)

        if order_by:
            sort_dir = (
                firestore.Query.ASCENDING
                if direction == "ASCENDING"
                else firestore.Query.DESCENDING
            )
            query_ref = query_ref.order_by(order_by, direction=sort_dir)

        if start_after:
            query_ref = query_ref.start_after(start_after)

        query_ref = query_ref.limit(limit)

        results: list[dict[str, Any]] = []
        for doc in query_ref.stream():
            data = doc.to_dict() or {}
            data["id"] = doc.id
            results.append(data)

        return results

    def count(self, filters: list[tuple[str, str, Any]] | None = None) -> int:
        """Count documents matching filters.

        Args:
            filters: Optional list of (field, operator, value) tuples.

        Returns:
            Number of matching documents.
        """
        query_ref: Any = self.collection
        if filters:
            for field, op, value in filters:
                query_ref = query_ref.where(field, op, value)

        count_query = query_ref.count()
        results = count_query.get()
        count_val: int = results[0][0].value if results else 0
        return count_val
