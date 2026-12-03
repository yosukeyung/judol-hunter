from dataclasses import dataclass
import re

from core.types.detection_category import DetectionCategory


@dataclass(frozen=True, slots=True)
class KeywordMatches:
    matched: bool
    indicators: list[str]
    possible_categories: list[DetectionCategory]


class KeywordFilterService:
    """Cheap recall-oriented pre-filter used before an AI request."""

    keywords = (
        "slot",
        "gacor",
        "maxwin",
        "scatter",
        "rtp",
        "togel",
        "sbobet",
        "depo",
        "deposit",
        "withdraw",
        "wd",
        "pragmatic",
        "zeus",
        "jackpot",
        "qris",
        "pinjol",
        "pinjaman online",
        "otp",
        "kata sandi",
        "verifikasi akun",
    )

    def analyze(self, content: str) -> KeywordMatches:
        lowered = content.casefold()
        indicators = [
            keyword
            for keyword in self.keywords
            if re.search(rf"\b{re.escape(keyword)}\b", lowered)
        ]
        return KeywordMatches(
            matched=len(indicators) >= 2,
            indicators=indicators,
            possible_categories=[DetectionCategory.JUDOL]
            if len(indicators) >= 2
            else [],
        )

    def matches(self, content: str) -> bool:
        return self.analyze(content).matched
