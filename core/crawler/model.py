from typing import Protocol

from core.entities.website import Website


class WebsiteCrawler(Protocol):
    """Protocol implemented by website crawling gateways."""

    async def crawl(self, url: str) -> Website:
        ...
