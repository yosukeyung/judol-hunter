from typing import Protocol


class DBClient(Protocol):
    async def open(self) -> None: ...

    async def close(self) -> None: ...
