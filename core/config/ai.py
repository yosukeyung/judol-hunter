from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class AIConfig:
    provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b-instruct-q4_K_M"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    deepseek_api_key: str = ""
    deepseek_model: str = "deepseek-chat"
    timeout_s: float = 120.0
    max_concurrent_analyses: int = 3
    max_content_length: int = 50000


def load_ai_config(reader: EnvReader) -> AIConfig:
    return AIConfig(
        provider=reader.get_str("AI_PROVIDER", "ollama"),
        ollama_base_url=reader.get_str("OLLAMA_BASE_URL", "http://localhost:11434"),
        ollama_model=reader.get_str("OLLAMA_MODEL", "qwen2.5:7b-instruct-q4_K_M"),
        openai_api_key=reader.get_str("OPENAI_API_KEY", ""),
        openai_model=reader.get_str("OPENAI_MODEL", "gpt-4o-mini"),
        gemini_api_key=reader.get_str("GEMINI_API_KEY", ""),
        gemini_model=reader.get_str("GEMINI_MODEL", "gemini-2.5-flash"),
        deepseek_api_key=reader.get_str("DEEPSEEK_API_KEY", ""),
        deepseek_model=reader.get_str("DEEPSEEK_MODEL", "deepseek-chat"),
        timeout_s=reader.get_float("AI_TIMEOUT_S", 120.0, min_value=0.1),
        max_concurrent_analyses=reader.get_int("AI_MAX_CONCURRENT", 3, min_value=1),
        max_content_length=reader.get_int("AI_MAX_CONTENT_LENGTH", 50000, min_value=1),
    )
