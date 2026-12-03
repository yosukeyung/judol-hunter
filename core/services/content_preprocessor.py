from abc import ABC, abstractmethod

from core.entities.website import Website


class ContentPreprocessorService(ABC):
    """Contract for converting fetched website content into evidence."""

    @abstractmethod
    def process(self, website: Website) -> Website:
        """Extract classification-ready content from a website."""
        raise NotImplementedError
