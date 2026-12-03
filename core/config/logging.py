import logging
from dataclasses import dataclass

from core.config.env import EnvReader

DEFAULT_LOG_LEVEL = "INFO"


@dataclass(frozen=True, slots=True)
class LoggingConfig:
    """Logging configuration loaded from environment variables."""

    level: str = DEFAULT_LOG_LEVEL


def load_logging_config(reader: EnvReader) -> LoggingConfig:
    """Load logging configuration using the provided environment reader.

    Args:
        reader: Environment reader instance.

    Returns:
        Populated ``LoggingConfig`` instance with a normalized uppercase level.

    Raises:
        ValueError: If ``LOG_LEVEL`` is not a recognized Python logging level.
    """
    raw_level = reader.get_str("LOG_LEVEL", DEFAULT_LOG_LEVEL).strip()
    if not raw_level:
        return LoggingConfig(level=DEFAULT_LOG_LEVEL)

    normalized = raw_level.upper()
    if normalized not in logging.getLevelNamesMapping():
        raise ValueError(
            f"Environment variable LOG_LEVEL must be a valid log level, "
            f"got {raw_level!r}."
        )

    return LoggingConfig(level=normalized)
