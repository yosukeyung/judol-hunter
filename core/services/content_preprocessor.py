from typing import Protocol

from core.entities.website import Website


class ContentPreprocessor(Protocol):
    def process(self, website: Website) -> Website: ...
