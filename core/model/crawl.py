from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CrawlItem:
    """A URL to analyze, optionally with pre-fetched HTML or text."""

    url: str
    raw_html_or_text: str | None = None


@dataclass(frozen=True, slots=True)
class AnalysisFailure:
    """A URL whose analysis could not be completed."""

    url: str
    error: str
