import httpx2

from core.config.ai import AIConfig
from infrastructure.ai.base import AIClassifier
from infrastructure.ai.deepseek import DeepSeekClassifier
from infrastructure.ai.gemini import GeminiClassifier
from infrastructure.ai.ollama import OllamaClassifier
from infrastructure.ai.openai import OpenAIClassifier


def build_classifier(config: AIConfig) -> AIClassifier:
    if config.provider == "ollama":
        provider = config.ollama
        http_client = httpx2.AsyncClient(
            base_url=provider.base_url or "",
            timeout=config.timeout_s,
        )
        return OllamaClassifier(http_client, provider.model)
    if config.provider == "openai":
        provider = config.openai
        return OpenAIClassifier(
            provider.api_key or "", provider.model, config.timeout_s
        )
    if config.provider == "gemini":
        provider = config.gemini
        return GeminiClassifier(
            provider.api_key or "", provider.model, config.timeout_s
        )
    if config.provider == "deepseek":
        provider = config.deepseek
        return DeepSeekClassifier(
            provider.api_key or "", provider.model, config.timeout_s
        )
    raise ValueError(f"Unsupported AI_PROVIDER: {config.provider}")
