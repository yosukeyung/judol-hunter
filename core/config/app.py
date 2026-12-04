from dataclasses import dataclass, field
from pathlib import Path

from core.config.ai import AIConfig, load_ai_config
from core.config.crawler import CrawlerConfig, load_crawler_config
from core.config.database import DatabaseConfig, load_database_config
from core.config.env import EnvReader
from core.config.logging import LoggingConfig, load_logging_config
from core.config.redis import RedisConfig, load_redis_config
from core.config.result_submit import (
    ResultSubmitConfig,
    load_result_submit_config,
)


@dataclass(frozen=True, slots=True)
class AppConfig:
    """Top-level application configuration."""

    database: DatabaseConfig
    redis: RedisConfig
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    result_submit: ResultSubmitConfig = field(
        default_factory=ResultSubmitConfig
    )
    ai: AIConfig = field(default_factory=AIConfig)
    crawler: CrawlerConfig = field(default_factory=CrawlerConfig)


def load_config(env_file: Path | None = Path(".env")) -> AppConfig:
    """Load application configuration from environment variables and .env file.

    Values already set in ``os.environ`` take precedence over ``env_file``.
    If ``env_file`` does not exist or is ``None``, defaults are used for any
    unset variables.

    Args:
        env_file: Path to a ``.env`` file to read as fallback, or ``None`` to
            read only from ``os.environ``.

    Returns:
        Populated ``AppConfig`` instance.

    Raises:
        ValueError: If a numeric environment variable is invalid or out of range.
    """
    reader = EnvReader(env_file)
    return AppConfig(
        database=load_database_config(reader),
        redis=load_redis_config(reader),
        logging=load_logging_config(reader),
        result_submit=load_result_submit_config(reader),
        ai=load_ai_config(reader),
        crawler=load_crawler_config(reader),
    )
