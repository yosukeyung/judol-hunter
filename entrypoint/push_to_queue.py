import argparse
import asyncio
from collections.abc import Sequence
from pathlib import Path

from core.config.app import AppConfig
from core.config.bootstrap import bootstrap
from core.utils.key_builder import build_illegal_urls_redis_key
from infrastructure.logging.logger import get_logger
from infrastructure.queue.redis import RedisQueueClient

logger = get_logger(__name__)


async def push_urls_to_queue(config: AppConfig, urls: Sequence[str]) -> int:
    """Push non-empty URLs onto the configured Redis illegal URLs queue.

    Args:
        config: Application configuration.
        urls: Sequence of URL strings to enqueue.

    Returns:
        Number of URLs pushed to the queue.
    """
    cleaned_urls = [url.strip() for url in urls if url.strip()]
    if not cleaned_urls:
        logger.warning("No valid URLs to push to queue.")
        return 0

    queue_key = build_illegal_urls_redis_key(config.redis.prefix)
    async with RedisQueueClient(config.redis) as queue:
        queue_length = await queue.enqueue(queue_key, *cleaned_urls)

    logger.info(
        "Pushed %d URL(s) to %r (queue length: %d).",
        len(cleaned_urls),
        queue_key,
        queue_length,
    )
    return len(cleaned_urls)


def main(argv: Sequence[str] | None = None) -> None:
    """Entrypoint for pushing URLs to the Redis queue."""
    args = _parse_args(argv)
    config = bootstrap()
    urls = _collect_urls(args.urls, args.file)
    if not urls:
        logger.warning("No URLs provided; nothing pushed to queue.")
        return

    asyncio.run(push_urls_to_queue(config, urls))


def _parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Push illegal URLs to the Redis processing queue.",
    )
    parser.add_argument(
        "urls",
        nargs="*",
        help="One or more URLs to push to the queue.",
    )
    parser.add_argument(
        "-f",
        "--file",
        type=Path,
        default=None,
        help="Optional path to a file containing one URL per line.",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def _collect_urls(
    cli_urls: Sequence[str],
    file_path: Path | None,
) -> list[str]:
    collected = [url.strip() for url in cli_urls if url.strip()]
    if file_path is None:
        return collected

    if not file_path.is_file():
        raise FileNotFoundError(f"URL file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped:
                collected.append(stripped)

    return collected


if __name__ == "__main__":
    main()
