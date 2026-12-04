from typing import Protocol

from core.entity.website import Website


class CrawlError(Exception):
    """Raised when a website cannot be fetched or is not allowed."""


class WebsiteCrawler(Protocol):
    """Protocol implemented by website crawling gateways.

    Implementations must raise ``CrawlError`` for invalid, blocked, or
    unreachable URLs.
    """

    async def crawl(self, url: str) -> Website: ...
