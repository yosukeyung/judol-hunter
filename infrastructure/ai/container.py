from pathlib import Path

from core.config.app import AppConfig
from core.services.keyword_filter import KeywordFilter
from core.use_cases.analyze_batch import AnalyzeBatchUseCase
from core.use_cases.analyze_website import AnalyzeWebsiteUseCase
from infrastructure.ai.model import MockClassifier, OllamaClassifier, OpenAICompatibleClassifier
from infrastructure.repositories.json_repository import JSONRepository
from infrastructure.scraper.http_crawler import HTTPCrawler
from infrastructure.scraper.preprocessor import HTMLPreprocessor


def build_classifier(config: AppConfig):
    if config.ai.provider == "mock":
        return MockClassifier()
    if config.ai.provider == "ollama":
        return OllamaClassifier(config.ai.base_url, config.ai.model, config.ai.timeout_s)
    if config.ai.provider == "openai-compatible":
        return OpenAICompatibleClassifier(config.ai.base_url, config.ai.api_key, config.ai.model, config.ai.timeout_s)
    raise ValueError(f"Unsupported AI_PROVIDER: {config.ai.provider}")


def build_application(config: AppConfig, output_path: str | Path = "data/results/classifications.json") -> AnalyzeBatchUseCase:
    analyze = AnalyzeWebsiteUseCase(
        HTTPCrawler(config.ai.timeout_s, config.ai.max_content_length),
        HTMLPreprocessor(config.ai.max_content_length),
        KeywordFilter(),
        build_classifier(config),
        JSONRepository(output_path),
    )
    return AnalyzeBatchUseCase(analyze, config.ai.max_concurrent_analyses)
