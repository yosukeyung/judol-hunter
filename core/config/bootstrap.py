from pathlib import Path

from core.config.app import AppConfig, load_config
from infrastructure.logging.logger import configure_logging


def bootstrap(env_file: Path | None = Path(".env")) -> AppConfig:
    """Load application configuration and initialize core subsystems.

    Args:
        env_file: Path to a ``.env`` file to read as fallback, or ``None`` to
            read only from ``os.environ``.

    Returns:
        Initialized ``AppConfig`` instance.

    Raises:
        ValueError: If configuration values are invalid or out of range.
    """
    config = load_config(env_file=env_file)
    configure_logging(config.logging)
    return config
