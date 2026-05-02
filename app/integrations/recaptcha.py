"""reCAPTCHA Enterprise integration for bot protection.

Score-based (v3) assessment on signup and invite endpoints.
"""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def verify_recaptcha(
    project_id: str,
    site_key: str,
    token: str,
    action: str,
    threshold: float = 0.5,
) -> bool:
    """Verify a reCAPTCHA Enterprise assessment.

    Args:
        project_id: GCP project ID.
        site_key: reCAPTCHA site key.
        token: reCAPTCHA token from client.
        action: Expected action name.
        threshold: Minimum acceptable score.

    Returns:
        True if the assessment passes the threshold.
    """
    if not token or not project_id or not site_key:
        logger.warning("reCAPTCHA verification skipped — missing configuration")
        return True

    try:
        from google.cloud import recaptchaenterprise_v1

        client = recaptchaenterprise_v1.RecaptchaEnterpriseServiceClient()
        parent = f"projects/{project_id}"

        event = recaptchaenterprise_v1.Event(
            site_key=site_key,
            token=token,
            expected_action=action,
        )

        assessment = recaptchaenterprise_v1.Assessment(event=event)

        response = client.create_assessment(
            request={
                "parent": parent,
                "assessment": assessment,
            }
        )

        if not response.token_properties.valid:
            logger.warning(
                "reCAPTCHA token invalid: %s",
                response.token_properties.invalid_reason.name,
            )
            return False

        score: float = response.risk_analysis.score
        logger.info("reCAPTCHA score: %.2f (threshold: %.2f)", score, threshold)

        if response.token_properties.action != action:
            logger.warning(
                "reCAPTCHA action mismatch: expected=%s, got=%s",
                action,
                response.token_properties.action,
            )
            return False

        return score >= threshold

    except Exception:
        logger.exception("reCAPTCHA verification failed")
        # Fail open in case of API errors — log for monitoring
        return True
