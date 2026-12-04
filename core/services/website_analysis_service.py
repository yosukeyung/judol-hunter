import asyncio

from core.crawler.model import WebsiteCrawler
from core.entities.classification import Classification
from core.entities.website import Website
from core.enums.detection_category import DetectionCategory
from core.models.crawl import CrawlItem
from core.services.keyword_filter import KeywordFilterService
from core.utils.url_helper import normalize_url
from infrastructure.ai.base import AIClassifier
from infrastructure.scraper.preprocessors.base import ContentPreprocessor


class WebsiteAnalysisService:
    """Analyze one website and persist its classification result."""

    def __init__(
        self,
        crawler: WebsiteCrawler,
        preprocessor: ContentPreprocessor,
        keyword_filter: KeywordFilterService,
        classifier: AIClassifier,
        batch_max_concurrency: int = 3,
    ) -> None:
        self._crawler = crawler
        self._preprocessor = preprocessor
        self._keyword_filter = keyword_filter
        self._classifier = classifier
        self._semaphore = asyncio.Semaphore(max(1, batch_max_concurrency))

    async def analyze(
        self,
        url: str,
        raw_html_or_text: str | None = None,
    ) -> Classification:
        website = (
            await self._crawler.crawl(url)
            if raw_html_or_text is None
            else Website(
                url=url, normalized_url=url, html_content=raw_html_or_text
            )
        )
        website = self._preprocessor.process(website)
        content = " ".join(
            value
            for value in (
                website.title,
                website.meta_description,
                website.extracted_text,
            )
            if value
        )

        matches = self._keyword_filter.analyze(content)
        if matches.matched:
            try:
                ai_result = await self._classifier.classify(website)
                return Classification(
                    url=website.url,
                    is_illegal=ai_result.is_illegal,
                    category=ai_result.category,
                    confidence=ai_result.confidence,
                    indicators=ai_result.indicators,
                    reasoning=ai_result.reasoning,
                    provider=ai_result.provider,
                    model=ai_result.model,
                )
            except Exception as exc:
                return Classification(
                    url=website.url,
                    is_illegal=False,
                    category=DetectionCategory.CLEAN,
                    confidence=0,
                    indicators=[],
                    reasoning=f"Classification failed: {exc}",
                    provider=getattr(
                        self._classifier, "provider_name", "unknown"
                    ),
                )

        return Classification(
            url=website.url,
            is_illegal=False,
            category=DetectionCategory.CLEAN,
            confidence=90,
            indicators=[],
            reasoning="Insufficient suspicious keyword evidence for AI classification.",
            provider="keyword-filter",
            model="rules",
        )

    async def analyze_in_batch(
        self,
        items: list[str | CrawlItem],
    ) -> list[Classification | dict[str, str]]:
        unique: dict[str, tuple[str, str | None]] = {}
        for item in items:
            url = item if isinstance(item, str) else item["url"]
            raw = None if isinstance(item, str) else item.get("rawHtmlOrText")
            unique.setdefault(normalize_url(url), (url, raw))

        async def process(
            item: tuple[str, str | None],
        ) -> Classification | dict[str, str]:
            url, raw = item
            async with self._semaphore:
                try:
                    return await self.analyze(url, raw)
                except Exception as exc:
                    return {"url": url, "status": "failed", "error": str(exc)}

        return list(
            await asyncio.gather(*(process(item) for item in unique.values()))
        )
