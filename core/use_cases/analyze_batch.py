import asyncio
from typing import Protocol, TypedDict
from urllib.parse import urlsplit, urlunsplit

from core.entities.classification import Classification


def normalize_url(url: str) -> str:
    parsed = urlsplit(url.strip())
    scheme = parsed.scheme.casefold()
    hostname = (parsed.hostname or "").casefold().removeprefix("www.")
    if not scheme or not hostname:
        return url.strip()
    port = parsed.port
    default_port = (scheme == "http" and port == 80) or (scheme == "https" and port == 443)
    authority = hostname if not port or default_port else f"{hostname}:{port}"
    path = parsed.path.rstrip("/") or "/"
    query = "&".join(
        part for part in parsed.query.split("&")
        if part and part.split("=", 1)[0].casefold() not in {"ref", "aff"}
        and not part.split("=", 1)[0].casefold().startswith("utm_")
    )
    return urlunsplit((scheme, authority, path, query, ""))


class WebsiteAnalyzer(Protocol):
    async def execute(self, url: str, raw_html_or_text: str | None = None) -> Classification: ...


class CrawlItem(TypedDict, total=False):
    url: str
    rawHtmlOrText: str


class AnalyzeBatchUseCase:
    def __init__(self, analyzer: WebsiteAnalyzer, max_concurrency: int = 3) -> None:
        self._analyzer = analyzer
        self._semaphore = asyncio.Semaphore(max(1, max_concurrency))

    async def execute(self, items: list[str | CrawlItem]) -> list[Classification | dict[str, str]]:
        unique: dict[str, tuple[str, str | None]] = {}
        for item in items:
            url = item if isinstance(item, str) else item["url"]
            raw = None if isinstance(item, str) else item.get("rawHtmlOrText")
            unique.setdefault(normalize_url(url), (url, raw))

        async def process(item: tuple[str, str | None]) -> Classification | dict[str, str]:
            url, raw = item
            async with self._semaphore:
                try:
                    return await self._analyzer.execute(url, raw)
                except Exception as exc:
                    return {"url": url, "status": "failed", "error": str(exc)}

        return list(await asyncio.gather(*(process(item) for item in unique.values())))
