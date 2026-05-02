"""BigQuery analytics integration.

Streams events to BigQuery and powers the analytics dashboard
with team velocity, blocker frequency, and participation metrics.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from app.utils.helpers import utc_now

logger = logging.getLogger(__name__)


def stream_event(
    project_id: str,
    dataset_id: str,
    table_id: str,
    event: dict[str, Any],
) -> bool:
    """Stream an event to BigQuery.

    Args:
        project_id: GCP project ID.
        dataset_id: BigQuery dataset ID.
        table_id: BigQuery table ID.
        event: Event data to insert.

    Returns:
        True if the event was streamed successfully.
    """
    try:
        from google.cloud import bigquery

        client = bigquery.Client(project=project_id)
        table_ref = f"{project_id}.{dataset_id}.{table_id}"

        event["timestamp"] = utc_now().isoformat()

        errors = client.insert_rows_json(table_ref, [event])
        if errors:
            logger.error("BigQuery streaming insert errors: %s", errors)
            return False

        return True

    except Exception:
        logger.exception("Failed to stream event to BigQuery")
        return False


def query_team_velocity(
    project_id: str,
    dataset_id: str,
    team_id: str,
    days: int = 7,
) -> list[dict[str, Any]]:
    """Query team velocity (tasks completed per day) from BigQuery.

    Args:
        project_id: GCP project ID.
        dataset_id: BigQuery dataset ID.
        team_id: Team ID.
        days: Number of days to look back.

    Returns:
        List of daily velocity records.
    """
    try:
        from google.cloud import bigquery

        client = bigquery.Client(project=project_id)

        query = f"""
            SELECT
                DATE(timestamp) AS day,
                COUNT(*) AS tasks_completed
            FROM `{project_id}.{dataset_id}.events`
            WHERE team_id = @team_id
                AND event_type = 'task_moved'
                AND new_status = 'done'
                AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL @days DAY)
            GROUP BY day
            ORDER BY day DESC
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("team_id", "STRING", team_id),
                bigquery.ScalarQueryParameter("days", "INT64", days),
            ]
        )

        results = client.query(query, job_config=job_config).result()
        return [dict(row.items()) for row in results]

    except Exception:
        logger.exception("Failed to query team velocity")
        return []


def query_blocker_frequency(
    project_id: str,
    dataset_id: str,
    team_id: str,
    days: int = 30,
) -> float:
    """Query average blocker frequency from BigQuery.

    Args:
        project_id: GCP project ID.
        dataset_id: BigQuery dataset ID.
        team_id: Team ID.
        days: Number of days to look back.

    Returns:
        Average blockers per day.
    """
    try:
        from google.cloud import bigquery

        client = bigquery.Client(project=project_id)

        query = f"""
            SELECT
                AVG(daily_blockers) AS avg_blockers
            FROM (
                SELECT
                    DATE(timestamp) AS day,
                    COUNT(*) AS daily_blockers
                FROM `{project_id}.{dataset_id}.events`
                WHERE team_id = @team_id
                    AND event_type = 'update_posted'
                    AND has_blockers = TRUE
                    AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL @days DAY)
                GROUP BY day
            )
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("team_id", "STRING", team_id),
                bigquery.ScalarQueryParameter("days", "INT64", days),
            ]
        )

        results = client.query(query, job_config=job_config).result()
        for row in results:
            return float(row.avg_blockers or 0.0)
        return 0.0

    except Exception:
        logger.exception("Failed to query blocker frequency")
        return 0.0


def query_participation_rate(
    project_id: str,
    dataset_id: str,
    team_id: str,
    total_members: int,
    days: int = 7,
) -> float:
    """Query team participation rate from BigQuery.

    Args:
        project_id: GCP project ID.
        dataset_id: BigQuery dataset ID.
        team_id: Team ID.
        total_members: Total team members.
        days: Number of days to look back.

    Returns:
        Participation rate as a percentage (0-100).
    """
    if total_members == 0:
        return 0.0

    try:
        from google.cloud import bigquery

        client = bigquery.Client(project=project_id)

        query = f"""
            SELECT
                COUNT(DISTINCT user_id) AS active_members
            FROM `{project_id}.{dataset_id}.events`
            WHERE team_id = @team_id
                AND event_type = 'update_posted'
                AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL @days DAY)
        """

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("team_id", "STRING", team_id),
                bigquery.ScalarQueryParameter("days", "INT64", days),
            ]
        )

        results = client.query(query, job_config=job_config).result()
        for row in results:
            active = int(row.active_members or 0)
            return round((active / total_members) * 100, 1)
        return 0.0

    except Exception:
        logger.exception("Failed to query participation rate")
        return 0.0
