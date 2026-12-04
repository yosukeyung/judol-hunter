import re
from collections.abc import Mapping

from core.enum.detection_category import DetectionCategory
from core.model.keyword_filter import KeywordFilterResult

MIN_INDICATORS = 2

CATEGORY_KEYWORDS: Mapping[DetectionCategory, tuple[str, ...]] = {
    DetectionCategory.JUDOL: (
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
    ),
    DetectionCategory.PINJOL_ILEGAL: (
        "pinjol",
        "pinjaman online",
    ),
    DetectionCategory.PHISHING: (
        "otp",
        "kata sandi",
        "verifikasi akun",
    ),
}


class KeywordFilterService:
    """Cheap recall-oriented pre-filter used before an AI request."""

    def __init__(
        self,
        category_keywords: Mapping[
            DetectionCategory, tuple[str, ...]
        ] = CATEGORY_KEYWORDS,
        min_indicators: int = MIN_INDICATORS,
    ) -> None:
        self._min_indicators = min_indicators
        self._patterns = {
            category: [
                (keyword, re.compile(rf"\b{re.escape(keyword)}\b"))
                for keyword in keywords
            ]
            for category, keywords in category_keywords.items()
        }

    def analyze(self, content: str) -> KeywordFilterResult:
        """Find suspicious keywords and the categories they point to.

        Content matches once at least ``min_indicators`` distinct keywords
        are found, regardless of category.
        """
        lowered = content.casefold()
        indicators: list[str] = []
        categories: list[DetectionCategory] = []
        for category, patterns in self._patterns.items():
            hits = [
                keyword
                for keyword, pattern in patterns
                if pattern.search(lowered)
            ]
            if hits:
                indicators.extend(hits)
                categories.append(category)

        matched = len(indicators) >= self._min_indicators
        return KeywordFilterResult(
            matched=matched,
            indicators=indicators,
            possible_categories=categories if matched else [],
        )

    def matches(self, content: str) -> bool:
        return self.analyze(content).matched
