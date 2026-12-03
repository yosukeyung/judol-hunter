import unittest
from unittest.mock import MagicMock, patch

import httpx2

from core.config.app import AppConfig
from core.config.database import DatabaseConfig
from core.config.http import HttpClientConfig
from core.config.logging import LoggingConfig
from core.config.redis import RedisConfig
from core.config.result_submit import ResultSubmitConfig
from entrypoint.run_worker import main, process_next_batch, run_worker


class TestRunWorker(unittest.TestCase):
    """Unit tests for the Redis queue worker."""

    def test_process_next_batch_returns_zero_when_queue_empty(self) -> None:
        queue = MagicMock()
        queue.dequeue.return_value = None
        http = MagicMock()

        with patch("entrypoint.run_worker.time.sleep") as mock_sleep:
            count = process_next_batch(
                queue,
                http,
                "prefix_illegal_urls",
                ResultSubmitConfig(),
                poll_timeout_s=1,
            )

        self.assertEqual(count, 0)
        queue.dequeue.assert_called_once_with("prefix_illegal_urls", timeout=1)
        queue.dequeue_batch.assert_not_called()
        http.post.assert_not_called()
        mock_sleep.assert_not_called()

    def test_process_next_batch_pops_max_20_submits_and_cools_down(
        self,
    ) -> None:
        queue = MagicMock()
        queue.dequeue.return_value = "https://0.test"
        remaining_items = [f"https://{i}.test" for i in range(1, 20)]
        queue.dequeue_batch.return_value = remaining_items

        http = MagicMock()
        http.config = HttpClientConfig(
            url="https://api.example.test/submit",
            timeout_s=10.0,
        )
        result_submit = ResultSubmitConfig(batch_size=20, cooldown_s=3.0)

        with patch("entrypoint.run_worker.time.sleep") as mock_sleep:
            count = process_next_batch(
                queue,
                http,
                "prefix_illegal_urls",
                result_submit,
                poll_timeout_s=2,
            )

        self.assertEqual(count, 20)
        queue.dequeue.assert_called_once_with("prefix_illegal_urls", timeout=2)
        queue.dequeue_batch.assert_called_once_with("prefix_illegal_urls", 19)
        http.post.assert_called_once_with(
            "https://api.example.test/submit",
            json={"urls": ["https://0.test", *remaining_items]},
        )
        http.post.return_value.raise_for_status.assert_called_once()
        mock_sleep.assert_called_once_with(3.0)

    def test_process_next_batch_handles_http_error_and_cools_down(self) -> None:
        queue = MagicMock()
        queue.dequeue.return_value = "https://0.test"
        queue.dequeue_batch.return_value = []

        http = MagicMock()
        http.config = HttpClientConfig(url="https://api.example.test/submit")
        http.post.side_effect = httpx2.HTTPError("boom")
        result_submit = ResultSubmitConfig(batch_size=20, cooldown_s=3.0)

        with (
            self.assertLogs("entrypoint.run_worker", level="ERROR"),
            patch("entrypoint.run_worker.time.sleep") as mock_sleep,
        ):
            count = process_next_batch(
                queue,
                http,
                "prefix_illegal_urls",
                result_submit,
            )

        self.assertEqual(count, 1)
        mock_sleep.assert_called_once_with(3.0)

    def test_run_worker_requires_submit_url(self) -> None:
        config = AppConfig(
            database=DatabaseConfig(),
            redis=RedisConfig(),
            http=HttpClientConfig(url=""),
        )
        with self.assertRaises(ValueError):
            run_worker(config)

    def test_run_worker_uses_illegal_urls_key_and_loops(self) -> None:
        config = AppConfig(
            database=DatabaseConfig(),
            redis=RedisConfig(prefix="judol_"),
            http=HttpClientConfig(url="https://api.example.test/submit"),
        )

        with (
            patch("entrypoint.run_worker.RedisQueueClient") as mock_queue_cls,
            patch("entrypoint.run_worker.HttpClient") as mock_http_cls,
        ):
            mock_queue = mock_queue_cls.return_value.__enter__.return_value
            mock_queue.dequeue.return_value = None
            mock_http = mock_http_cls.return_value.__enter__.return_value
            mock_http.config = config.http

            run_worker(
                config,
                max_iterations=2,
                poll_timeout_s=1,
            )

        self.assertEqual(mock_queue.dequeue.call_count, 2)
        mock_queue.dequeue.assert_called_with("judol_illegal_urls", timeout=1)

    def test_main_bootstraps_and_runs_worker(self) -> None:
        config = AppConfig(
            database=DatabaseConfig(),
            redis=RedisConfig(),
            http=HttpClientConfig(url="https://api.example.test/submit"),
            logging=LoggingConfig(level="DEBUG"),
        )
        with (
            patch(
                "entrypoint.run_worker.bootstrap", return_value=config
            ) as mock_bootstrap,
            patch("entrypoint.run_worker.run_worker") as mock_run_worker,
        ):
            main()

        mock_bootstrap.assert_called_once_with()
        mock_run_worker.assert_called_once_with(config)
