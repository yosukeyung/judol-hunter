from typing import Protocol

from core.entities.website import Website


class ContentPreprocessor(Protocol):
    """Contract for converting fetched website content into evidence."""

    def process(self, website: Website) -> Website: ...
