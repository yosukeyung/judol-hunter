from dataclasses import dataclass

from core.types.detection_category import DetectionCategory


@dataclass(slots=True)
class Classification:
    """Validated classification result produced by a detector."""

    url: str
    is_illegal: bool
    category: DetectionCategory
    confidence: float
    indicators: list[str]
    reasoning: str
    provider: str = "unknown"
    model: str = "unknown"

    def to_dict(self) -> dict[str, object]:
        return {
            "url": self.url,
            "is_illegal": self.is_illegal,
            "category": self.category.value,
            "confidence": self.confidence,
            "indicators": self.indicators,
            "reasoning": self.reasoning,
            "provider": self.provider,
            "model": self.model,
        }
