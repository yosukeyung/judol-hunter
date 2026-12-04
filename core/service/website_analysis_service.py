import asyncio
from collections.abc import Sequence

from core.crawler.model import CrawlError, WebsiteCrawler
from core.entity.classification import Classification
from core.entity.website import Website
from core.enum.detection_category import DetectionCategory
from core.model.crawl import AnalysisFailure, CrawlItem
from core.service.keyword_filter import KeywordFilterService
from core.utils.url_helper import normalize_url
from infrastructure.ai.base import AIClassifier, ClassificationError
from infrastructure.logging.logger import get_logger
from infrastructure.scraper.preprocessors.base import ContentPreprocessor

logger = get_logger(__name__)


class WebsiteAnalysisService:
    """Crawl, pre-filter, and classify websites."""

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
        """Classify one website.

        Pages without enough suspicious keywords are marked clean without an
        AI call; everything else is sent to the classifier.

        Args:
            url: Website URL.
            raw_html_or_text: Pre-fetched content; when given, no crawl is made.

        Raises:
            CrawlError: If the website cannot be fetched.
            ClassificationError: If the AI classifier fails.
        """
        website = await self._load_website(url, raw_html_or_text)
        website = self._preprocessor.process(website)

        keyword_result = self._keyword_filter.analyze(_evidence_text(website))
        if not keyword_result.matched:
            return Classification(
                url=website.url,
                is_illegal=False,
                category=DetectionCategory.CLEAN,
                confidence=90,
                indicators=keyword_result.indicators,
                reasoning=(
                    "Insufficient suspicious keyword evidence for AI "
                    "classification."
                ),
                provider="keyword-filter",
                model="rules",
            )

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

    async def analyze_in_batch(
        self,
        items: Sequence[str | CrawlItem],
    ) -> list[Classification | AnalysisFailure]:
        """Classify many websites concurrently, deduplicated by URL.

        Failures are reported per item instead of aborting the batch.
        """
        unique: dict[str, CrawlItem] = {}
        for item in items:
            crawl_item = CrawlItem(url=item) if isinstance(item, str) else item
            unique.setdefault(normalize_url(crawl_item.url), crawl_item)

        return list(
            await asyncio.gather(
                *(self._analyze_guarded(item) for item in unique.values())
            )
        )

    async def _analyze_guarded(
        self, item: CrawlItem
    ) -> Classification | AnalysisFailure:
        async with self._semaphore:
            try:
                return await self.analyze(item.url, item.raw_html_or_text)
            except (CrawlError, ClassificationError) as exc:
                logger.warning("Analysis failed for %s: %s", item.url, exc)
                return AnalysisFailure(url=item.url, error=str(exc))

    async def _load_website(
        self, url: str, raw_html_or_text: str | None
    ) -> Website:
        if raw_html_or_text is None:
            return await self._crawler.crawl(url)

        return Website(
            url=url,
            normalized_url=normalize_url(url),
            html_content=raw_html_or_text,
        )


def _evidence_text(website: Website) -> str:
    # extracted_text already embeds title/meta, but they are kept explicitly
    # so a preprocessor that omits them still feeds the keyword filter.
    values = (website.title, website.meta_description, website.extracted_text)
    return " ".join(value for value in values if value)
