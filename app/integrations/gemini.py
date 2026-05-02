"""Vertex AI Gemini integration for digests and suggestions.

Uses the Vertex AI SDK (google-cloud-aiplatform) for all Gemini calls.
Prompts are loaded from the /prompts directory.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from app.constants import DIGEST_TEMPERATURE, SUGGESTION_TEMPERATURE
from app.models.schemas import GeminiDigestOutput, GeminiSuggestion

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).parent.parent.parent / "prompts"


def _load_prompt(name: str) -> str:
    """Load a prompt template from the prompts directory.

    Args:
        name: Prompt filename (without extension).

    Returns:
        Prompt template string.
    """
    prompt_path = PROMPTS_DIR / f"{name}.txt"
    if prompt_path.exists():
        return prompt_path.read_text(encoding="utf-8")
    logger.warning("Prompt template '%s' not found, using fallback", name)
    return ""


def generate_digest(
    project_id: str,
    location: str,
    model_name: str,
    updates_text: str,
    tasks_text: str,
    team_name: str,
) -> GeminiDigestOutput:
    """Generate an AI daily digest from team updates and tasks.

    Args:
        project_id: GCP project ID.
        location: Vertex AI location.
        model_name: Gemini model to use.
        updates_text: Formatted text of recent updates.
        tasks_text: Formatted text of current tasks.
        team_name: Name of the team.

    Returns:
        Structured digest output validated by Pydantic.
    """
    try:
        from vertexai.generative_models import GenerationConfig, GenerativeModel
        import vertexai

        vertexai.init(project=project_id, location=location)

        prompt_template = _load_prompt("digest")
        if not prompt_template:
            prompt_template = (
                "You are an AI team coordinator. Analyze the following team updates "
                "and tasks for team '{team_name}'. Generate a daily digest.\n\n"
                "UPDATES:\n{updates}\n\nTASKS:\n{tasks}\n\n"
                "Respond with ONLY valid JSON in this exact format:\n"
                '{{"summary": "...", "blockers": ["..."], '
                '"decisions_needed": ["..."], "suggested_priorities": ["..."]}}'
            )

        prompt = prompt_template.format(
            team_name=team_name,
            updates=updates_text,
            tasks=tasks_text,
        )

        model = GenerativeModel(model_name)
        generation_config = GenerationConfig(
            temperature=DIGEST_TEMPERATURE,
            max_output_tokens=2048,
            response_mime_type="application/json",
        )

        response = model.generate_content(
            prompt,
            generation_config=generation_config,
        )

        response_text: str = response.text
        parsed: dict[str, Any] = json.loads(response_text)
        return GeminiDigestOutput(**parsed)

    except Exception:
        logger.exception("Failed to generate digest")
        return GeminiDigestOutput(
            summary="Digest generation failed. Please try again later.",
            blockers=[],
            decisions_needed=[],
            suggested_priorities=[],
        )


def generate_suggestions(
    project_id: str,
    location: str,
    model_name: str,
    update_text: str,
) -> list[GeminiSuggestion]:
    """Generate inline task suggestions from an update.

    Args:
        project_id: GCP project ID.
        location: Vertex AI location.
        model_name: Gemini model to use (flash for speed).
        update_text: The update text to extract tasks from.

    Returns:
        List of suggested tasks.
    """
    try:
        from vertexai.generative_models import GenerationConfig, GenerativeModel
        import vertexai

        vertexai.init(project=project_id, location=location)

        prompt_template = _load_prompt("suggestions")
        if not prompt_template:
            prompt_template = (
                "Extract actionable tasks from this team update:\n\n"
                "{update_text}\n\n"
                "Respond with ONLY valid JSON array of objects with "
                '"task_title", "task_description", "priority" (low/medium/high) fields.'
            )

        prompt = prompt_template.format(update_text=update_text)

        model = GenerativeModel(model_name)
        generation_config = GenerationConfig(
            temperature=SUGGESTION_TEMPERATURE,
            max_output_tokens=1024,
            response_mime_type="application/json",
        )

        response = model.generate_content(
            prompt,
            generation_config=generation_config,
        )

        response_text: str = response.text
        parsed: list[dict[str, str]] = json.loads(response_text)
        return [GeminiSuggestion(**item) for item in parsed]

    except Exception:
        logger.exception("Failed to generate suggestions")
        return []
