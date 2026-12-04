import argparse
import asyncio
import json
from collections.abc import Sequence
from pathlib import Path

from core.config.app import AppConfig
from core.config.bootstrap import bootstrap
from core.entity.classification import Classification
from core.model.crawl import AnalysisFailure, CrawlItem
from core.service.keyword_filter import KeywordFilterService
from core.service.website_analysis_service import WebsiteAnalysisService
from infrastructure.ai.loader import build_classifier
from infrastructure.logging.logger import get_logger
from infrastructure.scraper.http_crawler import HTTPCrawler
from infrastructure.scraper.preprocessors.html import HTMLPreprocessor

logger = get_logger(__name__)

DEFAULT_INPUT_PATH = Path("mocks/samples.json")


def main(argv: Sequence[str] | None = None) -> None:
    """Run a JSON file of URLs through the detection pipeline."""
    args = _parse_args(argv)
    config = bootstrap()
    asyncio.run(run(config, args.input))


async def run(
    config: AppConfig,
    input_path: Path = DEFAULT_INPUT_PATH,
) -> list[Classification | AnalysisFailure]:
    """Analyze every item in ``input_path`` and log one result per URL.

    Args:
        config: Application configuration.
        input_path: JSON array of ``{"url", "rawHtmlOrText"?}`` objects or
            plain URL strings.

    Returns:
        One classification or failure per unique URL.

    Raises:
        FileNotFoundError: If ``input_path`` does not exist.
        ValueError: If the input file is not valid JSON.
        TypeError: If the input is not a list of valid items.
    """
    items = load_items(input_path)
    provider = config.ai.active_provider_config
    classifier = build_classifier(config.ai)
    service = WebsiteAnalysisService(
        HTTPCrawler(config.crawler.timeout_s, provider.max_content_length),
        HTMLPreprocessor(provider.max_content_length),
        KeywordFilterService(),
        classifier,
        batch_max_concurrency=provider.max_concurrent_analyses,
    )

    try:
        results = await service.analyze_in_batch(items)
    finally:
        await classifier.close()

    for result in results:
        _log_result(result)
    return results


def load_items(input_path: Path) -> list[CrawlItem]:
    """Parse a pipeline input file into crawl items.

    Raises:
        FileNotFoundError: If ``input_path`` does not exist.
        ValueError: If the JSON is malformed.
        TypeError: If the JSON is not an array or an item has no URL.
    """
    raw_items = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(raw_items, list):
        raise TypeError(f"{input_path} must contain a JSON array.")

    return [_to_crawl_item(raw_item) for raw_item in raw_items]


def _to_crawl_item(raw_item: object) -> CrawlItem:
    if isinstance(raw_item, str):
        return CrawlItem(url=raw_item)

    if not isinstance(raw_item, dict) or not isinstance(
        raw_item.get("url"), str
    ):
        raise TypeError(f"Invalid pipeline item: {raw_item!r}")

    raw_content = raw_item.get("rawHtmlOrText")
    return CrawlItem(
        url=raw_item["url"],
        raw_html_or_text=raw_content if isinstance(raw_content, str) else None,
    )


def _log_result(result: Classification | AnalysisFailure) -> None:
    if isinstance(result, AnalysisFailure):
        logger.error("FAILED %s: %s", result.url, result.error)
        return

    logger.info("RESULT %s", json.dumps(result.to_dict(), ensure_ascii=False))


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify websites listed in a JSON input file.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        type=Path,
        default=DEFAULT_INPUT_PATH,
        help=f"JSON input file (default: {DEFAULT_INPUT_PATH}).",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


if __name__ == "__main__":
    main()
