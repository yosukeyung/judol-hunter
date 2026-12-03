from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class RedisConfig:
    """Redis connection configuration loaded from environment variables."""

    host: str = "localhost"
    port: int = 6379
    username: str = ""
    password: str = ""
    name: int = 0
    prefix: str = "hackathon_anti_judol"


def load_redis_config(reader: EnvReader) -> RedisConfig:
    """Load Redis configuration using the provided environment reader.

    Args:
        reader: Environment reader instance.

    Returns:
        Populated ``RedisConfig`` instance.

    Raises:
        ValueError: If ``REDIS_PORT`` or ``REDIS_NAME`` is invalid or out of range.
    """
    return RedisConfig(
        host=reader.get_str("REDIS_HOST", "localhost"),
        port=reader.get_int("REDIS_PORT", 6379, min_value=1, max_value=65535),
        username=reader.get_str("REDIS_USERNAME", ""),
        password=reader.get_str("REDIS_PASSWORD", ""),
        name=reader.get_int("REDIS_NAME", 0, min_value=0),
        prefix=reader.get_str("REDIS_PREFIX", "hackathon_anti_judol"),
    )
