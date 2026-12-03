import unittest
from unittest.mock import MagicMock, patch

from core.config.redis import RedisConfig
from infrastructure.queue.client import RedisQueueClient


class TestRedisQueueClient(unittest.TestCase):
    """Unit tests for RedisQueueClient."""

    def test_initializes_redis_from_config(self) -> None:
        config = RedisConfig(
            host="redis.internal",
            port=6380,
            username="",
            password="secret",
            name=2,
        )
        with patch("infrastructure.queue.client.Redis") as mock_redis:
            queue = RedisQueueClient(config)

        mock_redis.assert_called_once_with(
            host="redis.internal",
            port=6380,
            db=2,
            username=None,
            password="secret",
            decode_responses=True,
        )
        queue.close()
        mock_redis.return_value.close.assert_called_once()

    def test_context_manager_closes_client(self) -> None:
        mock_client = MagicMock()
        with RedisQueueClient(RedisConfig(), client=mock_client) as queue:
            mock_client.ping.return_value = True
            self.assertTrue(queue.ping())

        mock_client.close.assert_called_once()

    def test_enqueue_and_length(self) -> None:
        mock_client = MagicMock()
        mock_client.rpush.return_value = 2
        mock_client.llen.return_value = 2
        queue = RedisQueueClient(RedisConfig(), client=mock_client)

        self.assertEqual(
            queue.enqueue("urls", "https://a.test", "https://b.test"), 2
        )
        mock_client.rpush.assert_called_once_with(
            "urls", "https://a.test", "https://b.test"
        )

        self.assertEqual(queue.enqueue("urls"), 2)
        mock_client.llen.assert_called_once_with("urls")

    def test_dequeue_non_blocking(self) -> None:
        mock_client = MagicMock()
        mock_client.lpop.side_effect = ["https://a.test", None]
        queue = RedisQueueClient(RedisConfig(), client=mock_client)

        self.assertEqual(queue.dequeue("urls"), "https://a.test")
        self.assertIsNone(queue.dequeue("urls"))

    def test_dequeue_blocking(self) -> None:
        mock_client = MagicMock()
        mock_client.blpop.side_effect = [("urls", "https://a.test"), None]
        queue = RedisQueueClient(RedisConfig(), client=mock_client)

        self.assertEqual(queue.dequeue("urls", timeout=5), "https://a.test")
        mock_client.blpop.assert_called_with(["urls"], timeout=5)
        self.assertIsNone(queue.dequeue("urls", timeout=5))

    def test_dequeue_negative_timeout_raises_value_error(self) -> None:
        queue = RedisQueueClient(RedisConfig(), client=MagicMock())
        with self.assertRaises(ValueError):
            queue.dequeue("urls", timeout=-1)

    def test_dequeue_batch(self) -> None:
        mock_client = MagicMock()
        mock_client.lpop.side_effect = [
            ["https://a.test", "https://b.test"],
            "https://c.test",
            None,
        ]
        queue = RedisQueueClient(RedisConfig(), client=mock_client)

        self.assertEqual(
            queue.dequeue_batch("urls", 20),
            ["https://a.test", "https://b.test"],
        )
        mock_client.lpop.assert_any_call("urls", count=20)
        self.assertEqual(queue.dequeue_batch("urls", 5), ["https://c.test"])
        self.assertEqual(queue.dequeue_batch("urls", 5), [])

    def test_dequeue_batch_invalid_max_items_raises_value_error(self) -> None:
        queue = RedisQueueClient(RedisConfig(), client=MagicMock())
        with self.assertRaises(ValueError):
            queue.dequeue_batch("urls", 0)
