import uuid
from dataclasses import dataclass, field

from core.entities.base import Entity
from core.enums.detection_category import DetectionCategory


@dataclass(slots=True)
class Classification(Entity):
    """Validated classification result produced by a detector."""

    __tablename__ = "classification"
    __pkname__ = "url"

    url: str
    is_illegal: bool
    category: DetectionCategory
    confidence: float
    indicators: list[str]
    reasoning: str
    id: uuid.UUID = field(default_factory=uuid.uuid7)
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
