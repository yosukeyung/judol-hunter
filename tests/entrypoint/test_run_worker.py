import asyncio
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

import httpx2

from core.config.app import AppConfig
from core.config.database import DatabaseConfig
from core.config.redis import RedisConfig
from core.config.result_submit import ResultSubmitConfig
from entrypoint.run_worker import main, process_next_batch, run

SUBMIT_URL = "https://api.example.test/submit"


def _make_config(url: str = SUBMIT_URL) -> AppConfig:
    return AppConfig(
        database=DatabaseConfig(),
        redis=RedisConfig(prefix="judol"),
        result_submit=ResultSubmitConfig(url=url, cooldown_s=0),
    )


class TestRunWorker(unittest.TestCase):
    """Unit tests for the Redis queue worker."""

    def test_process_next_batch_returns_zero_when_queue_empty(self) -> None:
        queue = AsyncMock()
        queue.dequeue.return_value = None
        http = MagicMock()

        with patch(
            "entrypoint.run_worker.asyncio.sleep", new_callable=AsyncMock
        ) as mock_sleep:
            count = asyncio.run(
                process_next_batch(
                    queue,
                    http,
                    "judol:illegal_urls",
                    ResultSubmitConfig(url=SUBMIT_URL),
                    poll_timeout_s=1,
                )
            )

        self.assertEqual(count, 0)
        queue.dequeue.assert_awaited_once_with("judol:illegal_urls", timeout=1)
        queue.dequeue_batch.assert_not_awaited()
        http.post.assert_not_called()
        mock_sleep.assert_not_awaited()

    def test_process_next_batch_pops_batch_submits_and_cools_down(
        self,
    ) -> None:
        queue = AsyncMock()
        queue.dequeue.return_value = "https://0.test"
        remaining_items = [f"https://{i}.test" for i in range(1, 20)]
        queue.dequeue_batch.return_value = remaining_items
        http = MagicMock()
        result_submit = ResultSubmitConfig(
            url=SUBMIT_URL, batch_size=20, cooldown_s=3.0
        )

        with patch(
            "entrypoint.run_worker.asyncio.sleep", new_callable=AsyncMock
        ) as mock_sleep:
            count = asyncio.run(
                process_next_batch(
                    queue,
                    http,
                    "judol:illegal_urls",
                    result_submit,
                    poll_timeout_s=2,
                )
            )

        self.assertEqual(count, 20)
        queue.dequeue.assert_awaited_once_with("judol:illegal_urls", timeout=2)
        queue.dequeue_batch.assert_awaited_once_with("judol:illegal_urls", 19)
        http.post.assert_called_once_with(
            SUBMIT_URL,
            json={"urls": ["https://0.test", *remaining_items]},
        )
        http.post.return_value.raise_for_status.assert_called_once()
        mock_sleep.assert_awaited_once_with(3.0)

    def test_process_next_batch_skips_batch_pop_for_batch_size_one(
        self,
    ) -> None:
        queue = AsyncMock()
        queue.dequeue.return_value = "https://0.test"

        count = asyncio.run(
            process_next_batch(
                queue,
                MagicMock(),
                "judol:illegal_urls",
                ResultSubmitConfig(url=SUBMIT_URL, batch_size=1, cooldown_s=0),
            )
        )

        self.assertEqual(count, 1)
        queue.dequeue_batch.assert_not_awaited()

    def test_process_next_batch_handles_http_error_and_cools_down(self) -> None:
        queue = AsyncMock()
        queue.dequeue.return_value = "https://0.test"
        queue.dequeue_batch.return_value = []
        http = MagicMock()
        http.post.side_effect = httpx2.HTTPError("boom")
        result_submit = ResultSubmitConfig(
            url=SUBMIT_URL, batch_size=20, cooldown_s=3.0
        )

        with (
            self.assertLogs("entrypoint.run_worker", level="ERROR"),
            patch(
                "entrypoint.run_worker.asyncio.sleep", new_callable=AsyncMock
            ) as mock_sleep,
        ):
            count = asyncio.run(
                process_next_batch(
                    queue, http, "judol:illegal_urls", result_submit
                )
            )

        self.assertEqual(count, 1)
        mock_sleep.assert_awaited_once_with(3.0)

    def test_run_requires_submit_url(self) -> None:
        with self.assertRaises(ValueError):
            asyncio.run(run(_make_config(url="")))

    def test_run_uses_illegal_urls_key_and_loops(self) -> None:
        config = _make_config()

        with (
            patch("entrypoint.run_worker.RedisQueueClient") as mock_queue_cls,
            patch("entrypoint.run_worker.HttpxClient") as mock_http_cls,
        ):
            mock_queue = AsyncMock()
            mock_queue.dequeue.return_value = None
            mock_queue_cls.return_value.__aenter__.return_value = mock_queue
            mock_http_cls.return_value.__aenter__.return_value = MagicMock()

            asyncio.run(run(config, max_iterations=2, poll_timeout_s=1))

        mock_http_cls.assert_called_once_with(SUBMIT_URL)
        self.assertEqual(mock_queue.dequeue.await_count, 2)
        mock_queue.dequeue.assert_awaited_with("judol:illegal_urls", timeout=1)

    def test_main_bootstraps_and_runs_worker(self) -> None:
        config = _make_config()
        with (
            patch(
                "entrypoint.run_worker.bootstrap", return_value=config
            ) as mock_bootstrap,
            patch(
                "entrypoint.run_worker.run", new_callable=AsyncMock
            ) as mock_run,
        ):
            main()

        mock_bootstrap.assert_called_once_with()
        mock_run.assert_awaited_once_with(config)
