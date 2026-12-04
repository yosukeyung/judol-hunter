import re
from html.parser import HTMLParser
from typing import ClassVar

from core.entities.website import Website
from infrastructure.scraper.preprocessors.base import ContentPreprocessorService


class HTMLPreprocessor(ContentPreprocessorService):
    def __init__(self, max_length: int = 2500) -> None:
        self._max_length = max_length

    def process(self, website: Website) -> Website:
        raw = website.html_content or ""
        parser = _TextParser()
        parser.feed(raw)
        website.title = website.title or parser.title or None
        website.meta_description = (
            website.meta_description or parser.description or None
        )
        sections = []
        if website.title:
            sections.append(f"TITLE: {website.title}")
        if website.meta_description:
            sections.append(f"META_DESC: {website.meta_description}")
        if parser.parts:
            sections.append(f"CONTENT: {' '.join(parser.parts)}")
        website.extracted_text = "\n".join(sections)[: self._max_length]
        return website


class _TextParser(HTMLParser):
    ignored: ClassVar = {
        "script",
        "style",
        "svg",
        "nav",
        "footer",
        "noscript",
        "iframe",
    }

    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self.description = ""
        self.parts: list[str] = []
        self._ignored = 0
        self._in_title = False

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        tag = tag.casefold()
        if tag in self.ignored:
            self._ignored += 1
        if tag == "title":
            self._in_title = True
        if tag == "meta":
            values = {key.casefold(): value or "" for key, value in attrs}
            if values.get("name", "").casefold() == "description":
                self.description = values.get("content", "")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.casefold()
        if tag == "title":
            self._in_title = False
        if tag in self.ignored and self._ignored:
            self._ignored -= 1

    def handle_data(self, data: str) -> None:
        value = re.sub(r"\s+", " ", data).strip()
        if not value or self._ignored:
            return
        if self._in_title:
            self.title = f"{self.title} {value}".strip()
        else:
            self.parts.append(value)
