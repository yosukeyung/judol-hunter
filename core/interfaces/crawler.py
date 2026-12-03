from typing import Protocol

from core.entities.website import Website


class WebsiteCrawler(Protocol):
    async def crawl(self, url: str) -> Website: ...
