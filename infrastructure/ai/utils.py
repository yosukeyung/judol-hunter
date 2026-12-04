import json
import math
from typing import Any

from core.enums.detection_category import DetectionCategory
from core.models.ai_model_result import AIModelResultModel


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
