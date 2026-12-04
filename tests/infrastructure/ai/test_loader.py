import asyncio
import unittest

from core.config.ai import AIConfig, AIProviderConfig
from infrastructure.ai.llms.deepseek import DeepSeekClassifier
from infrastructure.ai.llms.ollama import OllamaClassifier
from infrastructure.ai.llms.openai import OpenAIClassifier
from infrastructure.ai.loader import build_classifier


class TestBuildClassifier(unittest.TestCase):
    def test_builds_ollama_by_default(self) -> None:
        classifier = build_classifier(AIConfig())

        self.assertIsInstance(classifier, OllamaClassifier)
        asyncio.run(classifier.close())

    def test_builds_openai_with_key(self) -> None:
        config = AIConfig(
            provider="openai",
            openai=AIProviderConfig(model="gpt", api_key="key"),
        )

        self.assertIsInstance(build_classifier(config), OpenAIClassifier)

    def test_builds_deepseek_with_key(self) -> None:
        config = AIConfig(
            provider="deepseek",
            deepseek=AIProviderConfig(model="ds", api_key="key"),
        )

        self.assertIsInstance(build_classifier(config), DeepSeekClassifier)

    def test_missing_api_key_raises_value_error(self) -> None:
        for provider in ("openai", "gemini", "deepseek"):
            with self.subTest(provider=provider), self.assertRaises(ValueError):
                build_classifier(AIConfig(provider=provider))

    def test_unknown_provider_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            build_classifier(AIConfig(provider="nope"))
