import asyncio
import unittest

from core.services.batch_analysis_service import BatchAnalysisService

from core.utils.url_helper import normalize_url


class TestBatchAnalysisService(unittest.TestCase):
    def test_normalizes_tracking_parameters(self) -> None:
        self.assertEqual(
            normalize_url("HTTPS://Example.com:443/path?utm_source=x#part"),
            "https://example.com/path",
        )

    def test_deduplicates_urls(self) -> None:
        class WebsiteAnalysis:
            async def execute(
                self,
                url: str,
                raw_html_or_text: str | None = None,
            ) -> str:
                return url

        result = asyncio.run(
            BatchAnalysisService(WebsiteAnalysis()).execute(
                ["https://x.test", "https://x.test/"]
            )
        )
        self.assertEqual(result, ["https://x.test"])
