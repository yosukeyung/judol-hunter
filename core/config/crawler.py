from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class CrawlerConfig:
    """Crawler configuration loaded from environment variables."""

    timeout_s: float = 120.0


def load_crawler_config(reader: EnvReader) -> CrawlerConfig:
    """Load crawler configuration using the provided environment reader.

    Args:
        reader: Environment reader instance.

    Returns:
        Populated ``CrawlerConfig`` instance.

    Raises:
        ValueError: If ``CRAWLER_TIMEOUT_S`` is not a valid float.
    """
    return CrawlerConfig(
        timeout_s=reader.get_float("CRAWLER_TIMEOUT_S", 120.0, min_value=0.1),
    )
