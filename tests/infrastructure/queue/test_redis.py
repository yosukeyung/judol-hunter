import asyncio
import unittest
from unittest.mock import AsyncMock, patch

from core.config.redis import RedisConfig
from infrastructure.queue.redis import RedisQueueClient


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
        with patch("infrastructure.queue.redis.Redis") as mock_redis:
            mock_redis.return_value = AsyncMock()
            queue = RedisQueueClient(config)
            asyncio.run(queue.close())

        mock_redis.assert_called_once_with(
            host="redis.internal",
            port=6380,
            db=2,
            username=None,
            password="secret",
            decode_responses=True,
        )
        mock_redis.return_value.aclose.assert_awaited_once()

    def test_context_manager_pings_and_closes_client(self) -> None:
        mock_client = AsyncMock()
        mock_client.ping.return_value = True

        async def scenario() -> bool:
            async with RedisQueueClient(
                RedisConfig(), client=mock_client
            ) as queue:
                return await queue.ping()

        self.assertTrue(asyncio.run(scenario()))
        mock_client.aclose.assert_awaited_once()

    def test_enqueue_and_length(self) -> None:
        mock_client = AsyncMock()
        mock_client.rpush.return_value = 2
        mock_client.llen.return_value = 2
        queue = RedisQueueClient(RedisConfig(), client=mock_client)

        self.assertEqual(
            asyncio.run(
                queue.enqueue("urls", "https://a.test", "https://b.test")
            ),
            2,
        )
        mock_client.rpush.assert_awaited_once_with(
            "urls", "https://a.test", "https://b.test"
        )

        self.assertEqual(asyncio.run(queue.enqueue("urls")), 2)
        mock_client.llen.assert_awaited_once_with("urls")

    def test_dequeue_non_blocking_awaits_lpop(self) -> None:
        mock_client = AsyncMock()
        mock_client.lpop.side_effect = ["https://a.test", None]
        queue = RedisQueueClient(RedisConfig(), client=mock_client)

        self.assertEqual(asyncio.run(queue.dequeue("urls")), "https://a.test")
        self.assertIsNone(asyncio.run(queue.dequeue("urls")))
        self.assertEqual(mock_client.lpop.await_count, 2)

    def test_dequeue_blocking(self) -> None:
        mock_client = AsyncMock()
        mock_client.blpop.side_effect = [("urls", "https://a.test"), None]
        queue = RedisQueueClient(RedisConfig(), client=mock_client)

        self.assertEqual(
            asyncio.run(queue.dequeue("urls", timeout=5)), "https://a.test"
        )
        mock_client.blpop.assert_awaited_with(["urls"], timeout=5)
        self.assertIsNone(asyncio.run(queue.dequeue("urls", timeout=5)))

    def test_dequeue_negative_timeout_raises_value_error(self) -> None:
        queue = RedisQueueClient(RedisConfig(), client=AsyncMock())
        with self.assertRaises(ValueError):
            asyncio.run(queue.dequeue("urls", timeout=-1))

    def test_dequeue_batch(self) -> None:
        mock_client = AsyncMock()
        mock_client.lpop.side_effect = [
            ["https://a.test", "https://b.test"],
            "https://c.test",
            None,
        ]
        queue = RedisQueueClient(RedisConfig(), client=mock_client)

        self.assertEqual(
            asyncio.run(queue.dequeue_batch("urls", 20)),
            ["https://a.test", "https://b.test"],
        )
        mock_client.lpop.assert_any_await("urls", count=20)
        self.assertEqual(
            asyncio.run(queue.dequeue_batch("urls", 5)), ["https://c.test"]
        )
        self.assertEqual(asyncio.run(queue.dequeue_batch("urls", 5)), [])

    def test_dequeue_batch_invalid_max_items_raises_value_error(self) -> None:
        queue = RedisQueueClient(RedisConfig(), client=AsyncMock())
        with self.assertRaises(ValueError):
            asyncio.run(queue.dequeue_batch("urls", 0))
