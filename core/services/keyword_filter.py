import re

from core.enums.detection_category import DetectionCategory
from core.models.keyword_filter import KeywordFilterResult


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

    def analyze(self, content: str) -> KeywordFilterResult:
        lowered = content.casefold()
        indicators = [
            keyword
            for keyword in self.keywords
            if re.search(rf"\b{re.escape(keyword)}\b", lowered)
        ]
        return KeywordFilterResult(
            matched=len(indicators) >= 2,
            indicators=indicators,
            possible_categories=[DetectionCategory.JUDOL]
            if len(indicators) >= 2
            else [],
        )

    def matches(self, content: str) -> bool:
        return self.analyze(content).matched
