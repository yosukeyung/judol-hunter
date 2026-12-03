from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class AIConfig:
    provider: str = "mock"
    base_url: str = "http://localhost:11434"
    api_key: str = ""
    model: str = "qwen2.5:7b-instruct-q4_K_M"
    timeout_s: float = 120.0
    max_concurrent_analyses: int = 3
    max_content_length: int = 50000


def load_ai_config(reader: EnvReader) -> AIConfig:
    return AIConfig(
        provider=reader.get_str("AI_PROVIDER", "mock"),
        base_url=reader.get_str("AI_BASE_URL", "http://localhost:11434"),
        api_key=reader.get_str("AI_API_KEY", ""),
        model=reader.get_str("AI_MODEL", "qwen2.5:7b-instruct-q4_K_M"),
        timeout_s=reader.get_float("AI_TIMEOUT_S", 120.0, min_value=0.1),
        max_concurrent_analyses=reader.get_int("AI_MAX_CONCURRENT", 3, min_value=1),
        max_content_length=reader.get_int("AI_MAX_CONTENT_LENGTH", 50000, min_value=1),
    )
