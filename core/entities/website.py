from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(slots=True)
class Website:
    """Website evidence collected before classification."""

    url: str
    normalized_url: str
    title: str | None = None
    meta_description: str | None = None
    html_content: str | None = None
    extracted_text: str = ""
    status_code: int | None = None
    crawled_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
