import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from core.config.http import HttpClientConfig

from core.config.app import AppConfig
from core.config.database import DatabaseConfig
from core.config.redis import RedisConfig
from entrypoint.push_to_queue import main, push_urls_to_queue


def _make_config(prefix: str = "judol_") -> AppConfig:
    return AppConfig(
        database=DatabaseConfig(),
        redis=RedisConfig(prefix=prefix),
        http=HttpClientConfig(),
    )


class TestPushToQueue(unittest.TestCase):
    """Unit tests for the push_to_queue entrypoint."""

    def test_push_urls_to_queue_returns_zero_when_empty(self) -> None:
        config = _make_config()

        with (
            self.assertLogs("entrypoint.push_to_queue", level="WARNING"),
            patch(
                "entrypoint.push_to_queue.RedisQueueClient"
            ) as mock_queue_cls,
        ):
            count = push_urls_to_queue(config, ["", "   "])

        self.assertEqual(count, 0)
        mock_queue_cls.assert_not_called()

    def test_push_urls_to_queue_strips_and_enqueues(self) -> None:
        config = _make_config(prefix="test_")

        with patch(
            "entrypoint.push_to_queue.RedisQueueClient"
        ) as mock_queue_cls:
            mock_queue = mock_queue_cls.return_value.__enter__.return_value
            mock_queue.enqueue.return_value = 2

            count = push_urls_to_queue(
                config,
                ["  https://a.test  ", "", "https://b.test"],
            )

        self.assertEqual(count, 2)
        mock_queue_cls.assert_called_once_with(config.redis)
        mock_queue.enqueue.assert_called_once_with(
            "test_illegal_urls",
            "https://a.test",
            "https://b.test",
        )

    def test_main_pushes_cli_and_file_urls(self) -> None:
        config = _make_config(prefix="judol_")

        with TemporaryDirectory() as tmpdir:
            url_file = Path(tmpdir) / "urls.txt"
            url_file.write_text(
                "https://file1.test\n\n  https://file2.test  \n",
                encoding="utf-8",
            )

            with (
                patch(
                    "entrypoint.push_to_queue.bootstrap", return_value=config
                ) as mock_bootstrap,
                patch(
                    "entrypoint.push_to_queue.RedisQueueClient"
                ) as mock_queue_cls,
            ):
                mock_queue = mock_queue_cls.return_value.__enter__.return_value
                mock_queue.enqueue.return_value = 3

                main(["https://cli.test", "--file", str(url_file)])

        mock_bootstrap.assert_called_once_with()
        mock_queue.enqueue.assert_called_once_with(
            "judol_illegal_urls",
            "https://cli.test",
            "https://file1.test",
            "https://file2.test",
        )

    def test_main_warns_when_no_urls_provided(self) -> None:
        config = _make_config()

        with (
            self.assertLogs("entrypoint.push_to_queue", level="WARNING"),
            patch("entrypoint.push_to_queue.bootstrap", return_value=config),
            patch(
                "entrypoint.push_to_queue.RedisQueueClient"
            ) as mock_queue_cls,
        ):
            main([])

        mock_queue_cls.assert_not_called()

    def test_main_raises_when_file_missing(self) -> None:
        config = _make_config()

        with (
            TemporaryDirectory() as tmpdir,
            patch("entrypoint.push_to_queue.bootstrap", return_value=config),
            self.assertRaises(FileNotFoundError),
        ):
            main(["--file", str(Path(tmpdir) / "missing.txt")])
