from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class HttpClientConfig:
    """HTTP client configuration loaded from environment variables."""

    url: str = ""
    timeout_s: float = 10.0
    batch_size: int = 20
    cooldown_s: float = 3.0


def load_http_client_config(reader: EnvReader) -> HttpClientConfig:
    """Load HTTP client configuration using the provided environment reader.

    Args:
        reader: Environment reader instance.

    Returns:
        Populated ``HttpClientConfig`` instance.

    Raises:
        ValueError: If numeric HTTP client settings are invalid or out of range.
    """
    return HttpClientConfig(
        url=reader.get_str("RESULT_SUBMIT_URL", ""),
        timeout_s=reader.get_float(
            "RESULT_SUBMIT_TIMEOUT_S", 10.0, min_value=0.1
        ),
        batch_size=reader.get_int("RESULT_SUBMIT_BATCH_SIZE", 20, min_value=1),
        cooldown_s=reader.get_float(
            "RESULT_SUBMIT_COOLDOWN_S", 3.0, min_value=0.0
        ),
    )
