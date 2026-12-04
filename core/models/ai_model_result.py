from dataclasses import dataclass

from core.enums.detection_category import DetectionCategory


@dataclass(frozen=True, slots=True)
class AIModelResultModel:
    """Raw, provider-attributed classification returned by an AI gateway."""

    is_illegal: bool
    category: DetectionCategory
    confidence: float
    indicators: list[str]
    reasoning: str
    provider: str
    model: str
