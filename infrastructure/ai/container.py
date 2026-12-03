from core.config.ai import AIConfig
from core.config.app import AppConfig
from core.services.batch_analysis_service import BatchAnalysisService
from core.services.keyword_filter import KeywordFilterService
from core.services.website_analysis_service import WebsiteAnalysisService
from infrastructure.ai.model import (
    AIModel,
    DeepSeekClassifier,
    GeminiClassifier,
    OllamaClassifier,
    OpenAIClassifier,
)
from infrastructure.scraper.http_crawler import HTTPCrawler
from infrastructure.scraper.preprocessor import HTMLPreprocessor


def build_classifier(config: AIConfig) -> AIModel:
    if config.provider == "ollama":
        provider = config.ollama
        return OllamaClassifier(provider.base_url or "", provider.model, config.timeout_s)
    if config.provider == "openai":
        provider = config.openai
        return OpenAIClassifier(provider.api_key or "", provider.model, config.timeout_s)
    if config.provider == "gemini":
        provider = config.gemini
        return GeminiClassifier(provider.api_key or "", provider.model, config.timeout_s)
    if config.provider == "deepseek":
        provider = config.deepseek
        return DeepSeekClassifier(provider.api_key or "", provider.model, config.timeout_s)
    raise ValueError(f"Unsupported AI_PROVIDER: {config.provider}")


def build_application(
    config: AppConfig,
) -> BatchAnalysisService:
    analyze = WebsiteAnalysisService(
        HTTPCrawler(config.ai.timeout_s, config.ai.max_content_length),
        HTMLPreprocessor(config.ai.max_content_length),
        KeywordFilterService(),
        build_classifier(config.ai),
    )
    return BatchAnalysisService(analyze, config.ai.max_concurrent_analyses)
