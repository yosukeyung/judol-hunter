import httpx2

from core.config.ai import AIConfig
from infrastructure.ai.base import AIClassifier
from infrastructure.ai.llms.deepseek import DeepSeekClassifier
from infrastructure.ai.llms.gemini import GeminiClassifier
from infrastructure.ai.llms.ollama import OllamaClassifier
from infrastructure.ai.llms.openai import OpenAIClassifier


def build_classifier(config: AIConfig) -> AIClassifier:
    if config.provider == "ollama":
        provider = config.ollama
        http_client = httpx2.AsyncClient(
            base_url=provider.base_url or "",
        )
        return OllamaClassifier(config.ollama, http_client)
    if config.provider == "openai":
        provider = config.openai
        return OpenAIClassifier(config.openai)
    if config.provider == "gemini":
        provider = config.gemini
        return GeminiClassifier(config.gemini)
    if config.provider == "deepseek":
        provider = config.deepseek
        return DeepSeekClassifier(config.deepseek)
    raise ValueError(f"Unsupported AI_PROVIDER: {config.provider}")
