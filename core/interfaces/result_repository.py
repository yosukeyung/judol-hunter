from typing import Protocol

from core.entities.classification import Classification


class ResultRepository(Protocol):
    async def save(self, result: Classification) -> None: ...

    async def get_by_url(self, url: str) -> Classification | None: ...
