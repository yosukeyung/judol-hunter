import time

import httpx2

from core.config.app import AppConfig
from core.config.bootstrap import bootstrap
from core.config.http import HttpClientConfig
from core.config.result_submit import ResultSubmitConfig
from infrastructure.http.client import HttpClient
from infrastructure.logging.logger import get_logger
from infrastructure.queue.client import RedisQueueClient
from infrastructure.queue.utils import build_illegal_urls_redis_key

logger = get_logger(__name__)


def run_worker(
    config: AppConfig,
    *,
    max_iterations: int | None = None,
    poll_timeout_s: int = 1,
) -> None:
    """Run the Redis queue worker loop.

    Args:
        config: Application configuration.
        max_iterations: Optional loop limit (useful for testing).
        poll_timeout_s: Blocking wait timeout in seconds per poll.

    Raises:
        ValueError: If ``RESULT_SUBMIT_URL`` is not configured.
    """
    if not config.http.url:
        raise ValueError("RESULT_SUBMIT_URL must be configured.")

    queue_key = build_illegal_urls_redis_key(config.redis.prefix)
    iterations = 0

    with (
        RedisQueueClient(config.redis) as queue,
        HttpClient(config.http) as http,
    ):
        logger.info("Worker listening on Redis queue key %r.", queue_key)
        while max_iterations is None or iterations < max_iterations:
            process_next_batch(
                queue,
                http,
                config.http,
                queue_key,
                config.result_submit,
                poll_timeout_s=poll_timeout_s,
            )
            iterations += 1


def process_next_batch(
    queue: RedisQueueClient,
    http: HttpClient,
    http_config: HttpClientConfig,
    queue_key: str,
    result_submit: ResultSubmitConfig,
    *,
    poll_timeout_s: int = 1,
) -> int:
    """Wait for queue data, pop up to ``batch_size`` items, submit, and cool down.

    Args:
        queue: Redis queue client.
        http: HTTP client configured with target URL.
        queue_key: Redis key to consume items from.
        result_submit: Batch size and cooldown configuration.
        poll_timeout_s: Blocking wait timeout in seconds for the first item.

    Returns:
        Number of items processed in this batch (``0`` if no item arrived).
    """
    first_item = queue.dequeue(queue_key, timeout=poll_timeout_s)
    if first_item is None:
        return 0

    batch = [first_item]
    remaining = result_submit.batch_size - 1
    if remaining > 0:
        batch.extend(queue.dequeue_batch(queue_key, remaining))

    try:
        response = http.post(http_config.url, json={"urls": batch})
        response.raise_for_status()
        logger.info("Submitted %d URL(s) to %s.", len(batch), http_config.url)
    except httpx2.HTTPError:
        logger.exception(
            "Failed to submit %d URL(s) to %s.", len(batch), http_config.url
        )

    if result_submit.cooldown_s > 0:
        time.sleep(result_submit.cooldown_s)

    return len(batch)


def main() -> None:
    """Entrypoint for running the queue worker."""
    config = bootstrap()
    try:
        run_worker(config)
    except KeyboardInterrupt:
        logger.info("Worker stopped.")


if __name__ == "__main__":
    main()
