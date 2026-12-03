import asyncio
import json
from pathlib import Path

from core.config.bootstrap import bootstrap
from core.services.batch_analysis_service import BatchAnalysisService
from core.services.keyword_filter import KeywordFilterService
from core.services.website_analysis_service import WebsiteAnalysisService
from infrastructure.ai.loader import build_classifier
from infrastructure.scraper.http_crawler import HTTPCrawler
from infrastructure.scraper.preprocessor import HTMLPreprocessor


def main() -> None:
    """Run the local sample/pipeline input through the detector."""
    config = bootstrap()
    input_path = Path("data/samples.json")
    items = json.loads(input_path.read_text(encoding="utf-8"))

    async def run() -> None:
        analyze = WebsiteAnalysisService(
            HTTPCrawler(config.ai.timeout_s, config.ai.max_content_length),
            HTMLPreprocessor(config.ai.max_content_length),
            KeywordFilterService(),
            build_classifier(config.ai),
        )
        service = BatchAnalysisService(
            analyze, config.ai.max_concurrent_analyses
        )

        try:
            await service.execute(items)
        finally:
            await service.close()

    asyncio.run(run())


if __name__ == "__main__":
    main()
