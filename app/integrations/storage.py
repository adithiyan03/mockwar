"""Cloud Storage integration for file attachments.

Handles signed URL generation for uploads and downloads,
scoped to authenticated users and their teams.
"""

from __future__ import annotations

import logging
from datetime import timedelta

from app.utils.helpers import sanitize_filename, validate_file_extension

logger = logging.getLogger(__name__)


def generate_upload_url(
    bucket_name: str,
    team_id: str,
    user_id: str,
    filename: str,
    content_type: str = "application/octet-stream",
    expiration_minutes: int = 15,
) -> str | None:
    """Generate a signed URL for uploading a file.

    Args:
        bucket_name: Cloud Storage bucket name.
        team_id: Team ID for scoping.
        user_id: User ID for scoping.
        filename: Original filename.
        content_type: MIME type of the file.
        expiration_minutes: URL expiration time.

    Returns:
        Signed upload URL, or None on failure.
    """
    if not validate_file_extension(filename):
        logger.warning("Rejected file with invalid extension: %s", filename)
        return None

    safe_name = sanitize_filename(filename)
    blob_path = f"teams/{team_id}/uploads/{user_id}/{safe_name}"

    try:
        from google.cloud import storage

        client = storage.Client()
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(blob_path)

        url: str = blob.generate_signed_url(
            version="v4",
            expiration=timedelta(minutes=expiration_minutes),
            method="PUT",
            content_type=content_type,
        )
        return url

    except Exception:
        logger.exception("Failed to generate upload URL")
        return None


def generate_download_url(
    bucket_name: str,
    blob_path: str,
    expiration_minutes: int = 60,
) -> str | None:
    """Generate a signed URL for downloading a file.

    Args:
        bucket_name: Cloud Storage bucket name.
        blob_path: Full path to the blob.
        expiration_minutes: URL expiration time.

    Returns:
        Signed download URL, or None on failure.
    """
    try:
        from google.cloud import storage

        client = storage.Client()
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(blob_path)

        if not blob.exists():
            logger.warning("Blob not found: %s", blob_path)
            return None

        url: str = blob.generate_signed_url(
            version="v4",
            expiration=timedelta(minutes=expiration_minutes),
            method="GET",
        )
        return url

    except Exception:
        logger.exception("Failed to generate download URL")
        return None


def delete_blob(bucket_name: str, blob_path: str) -> bool:
    """Delete a blob from Cloud Storage.

    Args:
        bucket_name: Cloud Storage bucket name.
        blob_path: Full path to the blob.

    Returns:
        True if deleted successfully.
    """
    try:
        from google.cloud import storage

        client = storage.Client()
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(blob_path)
        blob.delete()
        return True

    except Exception:
        logger.exception("Failed to delete blob: %s", blob_path)
        return False
