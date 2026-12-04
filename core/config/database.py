from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class DatabasePoolConfig:
    """Database connection pool configuration loaded from environment variables."""

    min_size: int = 2
    max_size: int = 5
    max_idle_s: float = 60.0


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
    """Database connection configuration loaded from environment variables."""

    host: str = "localhost"
    port: int = 5432
    username: str = "hackathon_anti_judol"
    password: str = ""
    name: str = "hackathon_anti_judol"
    pool: DatabasePoolConfig = DatabasePoolConfig()


def load_database_config(reader: EnvReader) -> DatabaseConfig:
    """Load database configuration using the provided environment reader.

    Args:
        reader: Environment reader instance.

    Returns:
        Populated ``DatabaseConfig`` instance.

    Raises:
        ValueError: If ``DB_PORT`` is not a valid port integer (1-65535).
    """
    return DatabaseConfig(
        host=reader.get_str("DB_HOST", "localhost"),
        port=reader.get_int("DB_PORT", 5432, min_value=1, max_value=65535),
        username=reader.get_str("DB_USERNAME", "hackathon_anti_judol"),
        password=reader.get_str("DB_PASSWORD", ""),
        name=reader.get_str("DB_NAME", "hackathon_anti_judol"),
        pool=DatabasePoolConfig(
            min_size=reader.get_int("DB_POOL_MIN_SIZE", 2, min_value=1),
            max_size=reader.get_int("DB_POOL_MIN_SIZE", 5, min_value=1),
            max_idle_s=reader.get_float(
                "DB_POOL_MAX_IDLE_S", 60.0, min_value=0.1
            ),
        ),
    )
