import os
import unittest
from unittest.mock import patch

from core.config.ai import AIConfig, AIProviderConfig, load_ai_config
from core.config.env import EnvReader


class TestAIConfig(unittest.TestCase):
    def test_loads_provider_settings_without_changing_environment_names(
        self,
    ) -> None:
        environment = {
            "AI_PROVIDER": "openai",
            "OLLAMA_BASE_URL": "http://ollama.internal",
            "OLLAMA_MODEL": "local-model",
            "OPENAI_API_KEY": "openai-key",
            "OPENAI_MODEL": "openai-model",
            "GEMINI_API_KEY": "gemini-key",
            "GEMINI_MODEL": "gemini-model",
            "DEEPSEEK_API_KEY": "deepseek-key",
            "DEEPSEEK_MODEL": "deepseek-model",
        }
        with patch.dict(os.environ, environment, clear=True):
            config = load_ai_config(EnvReader(None))

        self.assertEqual(
            config.ollama,
            AIProviderConfig(
                model="local-model", base_url="http://ollama.internal"
            ),
        )
        self.assertEqual(
            config.openai, AIProviderConfig("openai-model", "openai-key")
        )
        self.assertEqual(
            config.gemini, AIProviderConfig("gemini-model", "gemini-key")
        )
        self.assertEqual(
            config.deepseek,
            AIProviderConfig("deepseek-model", "deepseek-key"),
        )
        self.assertIs(config.active_provider_config, config.openai)

    def test_default_provider_config_values_are_preserved(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = load_ai_config(EnvReader(None))

        self.assertEqual(config, AIConfig())
        self.assertIsNone(config.openai.api_key)
        self.assertEqual(config.provider, "ollama")
        self.assertEqual(config.ollama.base_url, "http://localhost:11434")
        self.assertEqual(config.ollama.model, "qwen2.5:7b-instruct-q4_K_M")
        self.assertEqual(config.openai.model, "gpt-4o-mini")
        self.assertEqual(config.gemini.model, "gemini-2.5-flash")
        self.assertEqual(config.deepseek.model, "deepseek-chat")
