import logging
from typing import TextIO

from core.config.logging import LoggingConfig

DEFAULT_LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"


def configure_logging(
    config: LoggingConfig | None = None,
    *,
    log_format: str = DEFAULT_LOG_FORMAT,
    stream: TextIO | None = None,
) -> None:
    """Configure root application logging from ``LoggingConfig``.

    Args:
        config: Logging configuration; defaults to ``LoggingConfig()`` when
            omitted.
        log_format: Format string passed to ``logging.basicConfig``.
        stream: Optional output stream for the root stream handler.

    Raises:
        ValueError: If the configured log level is not recognized.
    """
    resolved = config if config is not None else LoggingConfig()
    normalized_level = resolved.level.strip().upper()
    if normalized_level not in logging.getLevelNamesMapping():
        raise ValueError(f"Unsupported log level {resolved.level!r}.")

    logging.basicConfig(
        level=normalized_level,
        format=log_format,
        stream=stream,
        force=True,
    )


def get_logger(name: str) -> logging.Logger:
    """Return a module or component logger by name.

    Args:
        name: Logger name, typically ``__name__``.

    Returns:
        Configured ``logging.Logger`` instance.
    """
    return logging.getLogger(name)
