from types import TracebackType
from typing import Protocol


class QueueClient(Protocol):
    """Protocol implemented by Queue gateways."""

    async def __aenter__(self) -> None: ...

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None: ...

    async def enqueue(self, queue_key: str, *items: str) -> int: ...

    async def dequeue(
        self,
        queue_key: str,
        *,
        timeout: int | None = None,
    ) -> str | None: ...

    async def dequeue_batch(
        self, queue_key: str, max_items: int
    ) -> list[str]: ...

    async def length(self, queue_key: str) -> int: ...
