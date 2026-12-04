from dataclasses import dataclass

from core.config.env import EnvReader


@dataclass(frozen=True, slots=True)
class AIProviderConfig:
    """Provider-specific model and connection settings."""

    model: str
    api_key: str | None = None
    base_url: str | None = None
    timeout_s: float = 120.0
    max_concurrent_analyses: int = 3
    max_content_length: int = 50_000


@dataclass(frozen=True, slots=True)
class AIConfig:
    provider: str = "ollama"
    ollama: AIProviderConfig = AIProviderConfig(
        model="qwen2.5:7b-instruct-q4_K_M",
        base_url="http://localhost:11434",
    )
    openai: AIProviderConfig = AIProviderConfig(model="gpt-4o-mini")
    gemini: AIProviderConfig = AIProviderConfig(model="gemini-2.5-flash")
    deepseek: AIProviderConfig = AIProviderConfig(model="deepseek-chat")

    @property
    def active_provider_config(self) -> AIProviderConfig:
        """Return the provider configuration selected for this run."""
        try:
            return {
                "ollama": self.ollama,
                "openai": self.openai,
                "gemini": self.gemini,
                "deepseek": self.deepseek,
            }[self.provider]
        except KeyError as exc:
            raise ValueError(
                f"Unsupported AI_PROVIDER: {self.provider}"
            ) from exc


def load_ai_config(reader: EnvReader) -> AIConfig:
    return AIConfig(
        provider=reader.get_str("AI_PROVIDER", "ollama"),
        ollama=AIProviderConfig(
            model=reader.get_str("OLLAMA_MODEL", "qwen2.5:7b-instruct-q4_K_M"),
            base_url=reader.get_str(
                "OLLAMA_BASE_URL", "http://localhost:11434"
            ),
            timeout_s=reader.get_float(
                "OLLAMA_TIMEOUT_S", 120.0, min_value=0.1
            ),
            max_concurrent_analyses=reader.get_int(
                "OLLAMA_MAX_CONCURRENT", 3, min_value=1
            ),
            max_content_length=reader.get_int(
                "OLLAMA_MAX_CONTENT_LENGTH", 50_000, min_value=1
            ),
        ),
        openai=AIProviderConfig(
            model=reader.get_str("OPENAI_MODEL", "gpt-4o-mini"),
            api_key=reader.get_str("OPENAI_API_KEY") or None,
            timeout_s=reader.get_float(
                "OPENAI_TIMEOUT_S", 120.0, min_value=0.1
            ),
            max_concurrent_analyses=reader.get_int(
                "OPENAI_MAX_CONCURRENT", 3, min_value=1
            ),
            max_content_length=reader.get_int(
                "OPENAI_MAX_CONTENT_LENGTH", 50_000, min_value=1
            ),
        ),
        gemini=AIProviderConfig(
            model=reader.get_str("GEMINI_MODEL", "gemini-2.5-flash"),
            api_key=reader.get_str("GEMINI_API_KEY") or None,
            timeout_s=reader.get_float(
                "GEMINI_TIMEOUT_S", 120.0, min_value=0.1
            ),
            max_concurrent_analyses=reader.get_int(
                "GEMINI_MAX_CONCURRENT", 3, min_value=1
            ),
            max_content_length=reader.get_int(
                "GEMINI_MAX_CONTENT_LENGTH", 50_000, min_value=1
            ),
        ),
        deepseek=AIProviderConfig(
            model=reader.get_str("DEEPSEEK_MODEL", "deepseek-chat"),
            api_key=reader.get_str("DEEPSEEK_API_KEY") or None,
            timeout_s=reader.get_float(
                "DEEPSEEK_TIMEOUT_S", 120.0, min_value=0.1
            ),
            max_concurrent_analyses=reader.get_int(
                "DEEPSEEK_MAX_CONCURRENT", 3, min_value=1
            ),
            max_content_length=reader.get_int(
                "DEEPSEEK_MAX_CONTENT_LENGTH", 50_000, min_value=1
            ),
        ),
    )
