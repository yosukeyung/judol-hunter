from types import TracebackType
from typing import Self

from redis.asyncio import Redis

from core.config.redis import RedisConfig


class RedisQueueClient:
    """Redis-backed queue client."""

    def __init__(
        self,
        config: RedisConfig,
        *,
        decode_responses: bool = True,
        client: Redis | None = None,
    ) -> None:
        self._config = config
        self._client: Redis = (
            client
            if client is not None
            else Redis(
                host=config.host,
                port=config.port,
                db=config.name,
                username=config.username or None,
                password=config.password or None,
                decode_responses=decode_responses,
            )
        )

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the underlying Redis connection."""
        await self._client.aclose()

    async def ping(self) -> bool:
        """Return True if the Redis server responds to PING."""
        return bool(await self._client.ping())

    async def enqueue(self, queue_key: str, *items: str) -> int:
        """Push one or more items onto the tail of the queue.

        Args:
            queue_key: Redis list key.
            *items: Items to append to the queue.

        Returns:
            Updated length of the queue after pushing.
        """
        if not items:
            return await self.length(queue_key)
        return int(await self._client.rpush(queue_key, *items))

    async def dequeue(
        self,
        queue_key: str,
        *,
        timeout: int | None = None,
    ) -> str | None:
        """Pop and return the next item from the head of the queue.

        Args:
            queue_key: Redis list key.
            timeout: Optional blocking timeout in seconds. When ``None``,
                performs a non-blocking ``LPOP``. When ``0``, blocks
                indefinitely via ``BLPOP``.

        Returns:
            The popped item, or ``None`` if the queue is empty or timed out.
        """
        if timeout is None:
            item = await self._client.lpop(queue_key)
            return str(item) if item is not None else None

        if timeout < 0:
            raise ValueError(f"timeout must be >= 0, got {timeout}.")

        result = await self._client.blpop([queue_key], timeout=timeout)
        if result is None:
            return None
        return str(result[1])

    async def dequeue_batch(self, queue_key: str, max_items: int) -> list[str]:
        """Pop up to ``max_items`` items from the head of the queue.

        Args:
            queue_key: Redis list key.
            max_items: Maximum number of items to pop (must be >= 1).

        Returns:
            List of popped items in FIFO order (empty if the queue is empty).

        Raises:
            ValueError: If ``max_items`` is less than 1.
        """
        if max_items < 1:
            raise ValueError(f"max_items must be >= 1, got {max_items}.")

        result = await self._client.lpop(queue_key, count=max_items)
        if result is None:
            return []
        if isinstance(result, list):
            return [str(item) for item in result]
        return [str(result)]

    async def length(self, queue_key: str) -> int:
        """Return the number of items currently in the queue."""
        return int(await self._client.llen(queue_key))
