import asyncio
from typing import TypedDict

from core.entities.classification import Classification
from core.services.website_analysis_service import WebsiteAnalysisService
from core.utils.url_helper import normalize_url


class CrawlItem(TypedDict, total=False):
    url: str
    rawHtmlOrText: str


class BatchAnalysisService:
    """Deduplicate and concurrently execute website analysis requests."""

    def __init__(
        self,
        website_analysis: WebsiteAnalysisService,
        max_concurrency: int = 3,
    ) -> None:
        self._website_analysis = website_analysis
        self._semaphore = asyncio.Semaphore(max(1, max_concurrency))

    async def close(self) -> None:
        """Release resources held by the website analysis service."""
        await self._website_analysis.close()

    async def execute(
        self,
        items: list[str | CrawlItem],
    ) -> list[Classification | dict[str, str]]:
        unique: dict[str, tuple[str, str | None]] = {}
        for item in items:
            url = item if isinstance(item, str) else item["url"]
            raw = None if isinstance(item, str) else item.get("rawHtmlOrText")
            unique.setdefault(normalize_url(url), (url, raw))

        async def process(
            item: tuple[str, str | None],
        ) -> Classification | dict[str, str]:
            url, raw = item
            async with self._semaphore:
                try:
                    return await self._website_analysis.execute(url, raw)
                except Exception as exc:
                    return {"url": url, "status": "failed", "error": str(exc)}

        return list(
            await asyncio.gather(*(process(item) for item in unique.values()))
        )
