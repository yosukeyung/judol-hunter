from typing import TypedDict


class CrawlItem(TypedDict, total=False):
    url: str
    rawHtmlOrText: str
