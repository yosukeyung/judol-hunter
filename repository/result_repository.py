from abc import ABC, abstractmethod

from core.entities.classification import Classification


class ResultRepository(ABC):
    """Persistence contract for website classification results."""

    @abstractmethod
    async def save(self, result: Classification) -> None:
        """Persist a classification result."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_url(self, url: str) -> Classification | None:
        """Return the most recent result for a URL, if one exists."""
        raise NotImplementedError
