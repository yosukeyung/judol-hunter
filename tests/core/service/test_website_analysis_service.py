import asyncio
import unittest
from unittest.mock import AsyncMock

from core.crawler.model import CrawlError
from core.entity.classification import Classification
from core.entity.website import Website
from core.enum.detection_category import DetectionCategory
from core.model.ai_model_result import AIModelResultModel
from core.model.crawl import AnalysisFailure, CrawlItem
from core.service.keyword_filter import KeywordFilterService
from core.service.website_analysis_service import WebsiteAnalysisService
from infrastructure.ai.base import ClassificationError
from infrastructure.scraper.preprocessors.html import HTMLPreprocessor

GAMBLING_HTML = "<title>Slot Gacor</title><body>Deposit QRIS maxwin</body>"
NEWS_HTML = "<title>Berita</title><body>Cuaca cerah hari ini</body>"


def _ai_result() -> AIModelResultModel:
    return AIModelResultModel(
        is_illegal=True,
        category=DetectionCategory.JUDOL,
        confidence=88,
        indicators=["slot gacor"],
        reasoning="Gambling promotion.",
        provider="fake",
        model="fake-model",
    )


def _make_service(
    crawler: AsyncMock | None = None,
    classifier: AsyncMock | None = None,
) -> tuple[WebsiteAnalysisService, AsyncMock, AsyncMock]:
    crawler = crawler or AsyncMock()
    classifier = classifier or AsyncMock()
    classifier.classify.return_value = _ai_result()
    service = WebsiteAnalysisService(
        crawler,
        HTMLPreprocessor(),
        KeywordFilterService(),
        classifier,
    )
    return service, crawler, classifier


class TestWebsiteAnalysisService(unittest.TestCase):
    def test_clean_content_skips_ai(self) -> None:
        service, crawler, classifier = _make_service()

        result = asyncio.run(service.analyze("https://news.test", NEWS_HTML))

        self.assertEqual(result.category, DetectionCategory.CLEAN)
        self.assertEqual(result.provider, "keyword-filter")
        crawler.crawl.assert_not_awaited()
        classifier.classify.assert_not_awaited()

    def test_suspicious_content_uses_ai_result(self) -> None:
        service, _, classifier = _make_service()

        result = asyncio.run(
            service.analyze("https://slot.test", GAMBLING_HTML)
        )

        self.assertTrue(result.is_illegal)
        self.assertEqual(result.category, DetectionCategory.JUDOL)
        self.assertEqual(result.provider, "fake")
        website = classifier.classify.await_args.args[0]
        self.assertIn("Slot Gacor", website.extracted_text)

    def test_crawls_when_no_raw_content(self) -> None:
        crawler = AsyncMock()
        crawler.crawl.return_value = Website(
            url="https://slot.test",
            normalized_url="https://slot.test/",
            html_content=GAMBLING_HTML,
        )
        service, _, _ = _make_service(crawler=crawler)

        result = asyncio.run(service.analyze("https://slot.test"))

        crawler.crawl.assert_awaited_once_with("https://slot.test")
        self.assertTrue(result.is_illegal)

    def test_classification_error_propagates_from_analyze(self) -> None:
        classifier = AsyncMock()
        service, _, _ = _make_service(classifier=classifier)
        classifier.classify.side_effect = ClassificationError("down")

        with self.assertRaises(ClassificationError):
            asyncio.run(service.analyze("https://slot.test", GAMBLING_HTML))

    def test_batch_deduplicates_normalized_urls(self) -> None:
        service, _, _ = _make_service()

        results = asyncio.run(
            service.analyze_in_batch(
                [
                    CrawlItem("https://news.test", NEWS_HTML),
                    CrawlItem("https://www.news.test/?utm_source=x", NEWS_HTML),
                ]
            )
        )

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].url, "https://news.test")

    def test_batch_reports_failures_per_item(self) -> None:
        crawler = AsyncMock()
        crawler.crawl.side_effect = CrawlError("blocked")
        classifier = AsyncMock()
        service, _, _ = _make_service(crawler=crawler, classifier=classifier)
        classifier.classify.side_effect = ClassificationError("down")

        results = asyncio.run(
            service.analyze_in_batch(
                [
                    "https://private.test",
                    CrawlItem("https://slot.test", GAMBLING_HTML),
                    CrawlItem("https://news.test", NEWS_HTML),
                ]
            )
        )

        self.assertEqual(
            results[0], AnalysisFailure("https://private.test", "blocked")
        )
        self.assertEqual(
            results[1], AnalysisFailure("https://slot.test", "down")
        )
        self.assertIsInstance(results[2], Classification)
