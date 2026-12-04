import json
import math
from typing import Any

from core.entity.website import Website
from core.enum.detection_category import DetectionCategory
from core.model.ai_model_result import AIModelResultModel


def build_user_message(website: Website) -> str:
    """Render website evidence as the user turn sent to a classifier.

    The evidence is fenced so the model can tell untrusted page content
    apart from instructions.
    """
    return (
        f"URL: {website.url}\n"
        "<website_evidence>\n"
        f"{website.extracted_text}\n"
        "</website_evidence>"
    )


def parse_model_response(
    raw: str,
    provider: str,
    model: str,
) -> AIModelResultModel:
    """Parse and normalize a provider response into the gateway result model."""
    try:
        payload: Any = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid classifier response: {exc}") from exc

    if not isinstance(payload, dict):
        raise TypeError("Classifier response was not a JSON object")

    category_value = payload.get("category", DetectionCategory.CLEAN.value)

    try:
        category = DetectionCategory(category_value)
    except ValueError:
        category = DetectionCategory.CLEAN

    try:
        confidence = float(payload.get("confidence", 0))
    except TypeError, ValueError:
        confidence = 0

    if not math.isfinite(confidence):
        confidence = 0

    indicators = payload.get("indicators", [])
    indicators = (
        [item for item in indicators if isinstance(item, str)][:5]
        if isinstance(indicators, list)
        else []
    )
    reasoning = payload.get("reasoning", "No reasoning provided")

    return AIModelResultModel(
        is_illegal=bool(
            payload.get("is_illegal", payload.get("isIllegal", False))
        ),
        category=category,
        confidence=max(0, min(100, confidence)),
        indicators=indicators,
        reasoning=(
            reasoning if isinstance(reasoning, str) else "No reasoning provided"
        ),
        provider=provider,
        model=model,
    )
