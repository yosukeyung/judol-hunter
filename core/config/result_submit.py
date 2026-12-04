from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class ResultSubmitConfig:
    """Result submission batching configuration loaded from environment variables."""

    url: str = ""
    timeout_s: float = 10.0
    batch_size: int = 20
    cooldown_s: float = 3.0


def load_result_submit_config(reader: EnvReader) -> ResultSubmitConfig:
    """Load result submission configuration using the provided environment reader.

    Args:
        reader: Environment reader instance.

    Returns:
        Populated ``ResultSubmitConfig`` instance.

    Raises:
        ValueError: If numeric result submission settings are invalid or out of
            range.
    """
    return ResultSubmitConfig(
        batch_size=reader.get_int("RESULT_SUBMIT_BATCH_SIZE", 20, min_value=1),
        cooldown_s=reader.get_float(
            "RESULT_SUBMIT_COOLDOWN_S", 3.0, min_value=0.0
        ),
        url=reader.get_str("RESULT_SUBMIT_URL", ""),
        timeout_s=reader.get_float(
            "RESULT_SUBMIT_TIMEOUT_S", 10.0, min_value=0.1
        ),
    )
