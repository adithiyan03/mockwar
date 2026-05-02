"""Cloud DLP integration for PII detection and redaction.

Scans user-submitted content for personally identifiable information
before storing in Firestore or sending to Gemini.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


class DlpScanResult:
    """Result of a DLP scan.

    Attributes:
        has_pii: Whether PII was detected.
        findings: List of PII findings.
        redacted_text: Text with PII redacted.
        original_text: Original text before redaction.
    """

    def __init__(
        self,
        has_pii: bool,
        findings: list[dict[str, Any]],
        redacted_text: str,
        original_text: str,
    ) -> None:
        """Initialize DLP scan result.

        Args:
            has_pii: Whether PII was detected.
            findings: List of PII findings.
            redacted_text: Text with PII redacted.
            original_text: Original text.
        """
        self.has_pii = has_pii
        self.findings = findings
        self.redacted_text = redacted_text
        self.original_text = original_text


def scan_content(
    project_id: str,
    text: str,
    redact: bool = True,
) -> DlpScanResult:
    """Scan text content for PII using Cloud DLP.

    Args:
        project_id: GCP project ID.
        text: Text content to scan.
        redact: Whether to return redacted text.

    Returns:
        DlpScanResult with findings and optionally redacted text.
    """
    if not text or not project_id:
        return DlpScanResult(
            has_pii=False,
            findings=[],
            redacted_text=text,
            original_text=text,
        )

    try:
        import google.cloud.dlp_v2 as dlp

        client = dlp.DlpServiceClient()
        parent = f"projects/{project_id}"

        # Define info types to scan for
        info_types = [
            {"name": "EMAIL_ADDRESS"},
            {"name": "PHONE_NUMBER"},
            {"name": "US_SOCIAL_SECURITY_NUMBER"},
            {"name": "CREDIT_CARD_NUMBER"},
            {"name": "PERSON_NAME"},
            {"name": "STREET_ADDRESS"},
        ]

        inspect_config = {
            "info_types": info_types,
            "min_likelihood": dlp.Likelihood.POSSIBLE,
            "include_quote": True,
        }

        item = {"value": text}

        # Inspect content
        inspect_response = client.inspect_content(
            request={
                "parent": parent,
                "inspect_config": inspect_config,
                "item": item,
            }
        )

        findings: list[dict[str, Any]] = []
        has_pii = False

        if inspect_response.result.findings:
            has_pii = True
            for finding in inspect_response.result.findings:
                findings.append({
                    "info_type": finding.info_type.name,
                    "likelihood": finding.likelihood.name,
                    "quote": finding.quote if finding.quote else "",
                })

        # Redact if PII found and redaction requested
        redacted_text = text
        if has_pii and redact:
            deidentify_config = {
                "info_type_transformations": {
                    "transformations": [
                        {
                            "primitive_transformation": {
                                "replace_with_info_type_config": {}
                            }
                        }
                    ]
                }
            }

            deidentify_response = client.deidentify_content(
                request={
                    "parent": parent,
                    "deidentify_config": deidentify_config,
                    "inspect_config": inspect_config,
                    "item": item,
                }
            )
            redacted_text = deidentify_response.item.value

        return DlpScanResult(
            has_pii=has_pii,
            findings=findings,
            redacted_text=redacted_text,
            original_text=text,
        )

    except Exception:
        logger.exception("DLP scan failed")
        return DlpScanResult(
            has_pii=False,
            findings=[],
            redacted_text=text,
            original_text=text,
        )
