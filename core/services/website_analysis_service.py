from core.entities.classification import Classification
from core.entities.website import Website
from core.interfaces.classifier import Classifier
from core.interfaces.crawler import WebsiteCrawler
from core.services.content_preprocessor import ContentPreprocessorService
from core.services.keyword_filter import KeywordFilterService
from core.types.detection_category import DetectionCategory


class WebsiteAnalysisService:
    """Analyze one website and persist its classification result."""

    def __init__(
        self,
        crawler: WebsiteCrawler,
        preprocessor: ContentPreprocessorService,
        keyword_filter: KeywordFilterService,
        classifier: Classifier,
    ) -> None:
        self._crawler = crawler
        self._preprocessor = preprocessor
        self._keyword_filter = keyword_filter
        self._classifier = classifier

    async def close(self) -> None:
        """Release resources held by an injected classifier, when supported."""
        close = getattr(self._classifier, "close", None)
        if close is not None:
            await close()

    async def execute(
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
        if not matches.matched:
            result = Classification(
                url=website.url,
                is_illegal=False,
                category=DetectionCategory.CLEAN,
                confidence=90,
                indicators=[],
                reasoning="Insufficient suspicious keyword evidence for AI classification.",
                provider="keyword-filter",
                model="rules",
            )
        else:
            try:
                ai_result = await self._classifier.classify(website)
                result = Classification(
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
                result = Classification(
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
        return result
