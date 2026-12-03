from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
    """Database connection configuration loaded from environment variables."""

    host: str = "localhost"
    port: int = 5432
    username: str = "hackathon_anti_judol"
    password: str = ""
    name: str = "hackathon_anti_judol"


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
    )
