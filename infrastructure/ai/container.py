from pathlib import Path

from core.config.app import AppConfig
from core.services.batch_analysis_service import BatchAnalysisService
from core.services.keyword_filter import KeywordFilterService
from core.services.website_analysis_service import WebsiteAnalysisService
from infrastructure.ai.model import (
    DeepSeekClassifier,
    GeminiClassifier,
    MockClassifier,
    OllamaClassifier,
    OpenAIClassifier,
)
from repository.impl.result_repository_impl import JSONResultRepository
from infrastructure.scraper.http_crawler import HTTPCrawler
from infrastructure.scraper.preprocessor import HTMLPreprocessor


def build_classifier(config: AppConfig):
    if config.ai.provider == "mock":
        return MockClassifier()
    if config.ai.provider == "ollama":
        return OllamaClassifier(config.ai.ollama_base_url, config.ai.ollama_model, config.ai.timeout_s)
    if config.ai.provider == "openai":
        return OpenAIClassifier(config.ai.openai_api_key, config.ai.openai_model, config.ai.timeout_s)
    if config.ai.provider == "gemini":
        return GeminiClassifier(config.ai.gemini_api_key, config.ai.gemini_model, config.ai.timeout_s)
    if config.ai.provider == "deepseek":
        return DeepSeekClassifier(config.ai.deepseek_api_key, config.ai.deepseek_model, config.ai.timeout_s)
    raise ValueError(f"Unsupported AI_PROVIDER: {config.ai.provider}")


def build_application(
    config: AppConfig,
    output_path: str | Path = "data/results/classifications.json",
) -> BatchAnalysisService:
    analyze = WebsiteAnalysisService(
        HTTPCrawler(config.ai.timeout_s, config.ai.max_content_length),
        HTMLPreprocessor(config.ai.max_content_length),
        KeywordFilterService(),
        build_classifier(config),
        JSONResultRepository(output_path),
    )
    return BatchAnalysisService(analyze, config.ai.max_concurrent_analyses)
