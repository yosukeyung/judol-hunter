from dataclasses import dataclass

from core.enums.detection_category import DetectionCategory


@dataclass(frozen=True, slots=True)
class KeywordFilterResult:
    """Service result of filtering keyword from text"""

    matched: bool
    indicators: list[str]
    possible_categories: list[DetectionCategory]
