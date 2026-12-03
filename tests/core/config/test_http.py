import os
import unittest
from unittest.mock import patch

from core.config.env import EnvReader
from core.config.http import HttpClientConfig, load_http_client_config


class TestHttpClientConfig(unittest.TestCase):
    """Unit tests for HttpClientConfig loading."""

    def test_defaults(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = load_http_client_config(EnvReader(None))

        self.assertEqual(config, HttpClientConfig())

    def test_loads_from_env(self) -> None:
        env = {
            "RESULT_SUBMIT_URL": "https://api.example.test/submit",
            "RESULT_SUBMIT_TIMEOUT_S": "15.5",
            "RESULT_SUBMIT_BATCH_SIZE": "50",
            "RESULT_SUBMIT_COOLDOWN_S": "1.5",
        }
        with patch.dict(os.environ, env, clear=True):
            config = load_http_client_config(EnvReader(None))

        self.assertEqual(config.url, "https://api.example.test/submit")
        self.assertEqual(config.timeout_s, 15.5)
        self.assertEqual(config.batch_size, 50)
        self.assertEqual(config.cooldown_s, 1.5)

    def test_invalid_values_raise_value_error(self) -> None:
        with (
            patch.dict(
                os.environ, {"RESULT_SUBMIT_TIMEOUT_S": "0"}, clear=True
            ),
            self.assertRaises(ValueError),
        ):
            load_http_client_config(EnvReader(None))

        with (
            patch.dict(
                os.environ, {"RESULT_SUBMIT_BATCH_SIZE": "0"}, clear=True
            ),
            self.assertRaises(ValueError),
        ):
            load_http_client_config(EnvReader(None))

        with (
            patch.dict(
                os.environ, {"RESULT_SUBMIT_COOLDOWN_S": "-1"}, clear=True
            ),
            self.assertRaises(ValueError),
        ):
            load_http_client_config(EnvReader(None))
