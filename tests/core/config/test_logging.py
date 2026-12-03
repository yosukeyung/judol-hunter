import os
import unittest
from unittest.mock import patch

from core.config.env import EnvReader
from core.config.logging import LoggingConfig, load_logging_config


class TestLoggingConfig(unittest.TestCase):
    """Unit tests for LoggingConfig loading."""

    def test_defaults(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = load_logging_config(EnvReader(None))

        self.assertEqual(config, LoggingConfig(level="INFO"))

    def test_loads_and_normalizes_level(self) -> None:
        with patch.dict(os.environ, {"LOG_LEVEL": "debug"}, clear=True):
            config = load_logging_config(EnvReader(None))

        self.assertEqual(config.level, "DEBUG")

        with patch.dict(os.environ, {"LOG_LEVEL": "  warning  "}, clear=True):
            config = load_logging_config(EnvReader(None))

        self.assertEqual(config.level, "WARNING")

    def test_blank_value_uses_default(self) -> None:
        with patch.dict(os.environ, {"LOG_LEVEL": "   "}, clear=True):
            config = load_logging_config(EnvReader(None))

        self.assertEqual(config.level, "INFO")

    def test_invalid_level_raises_value_error(self) -> None:
        with (
            patch.dict(os.environ, {"LOG_LEVEL": "verbose"}, clear=True),
            self.assertRaises(ValueError),
        ):
            load_logging_config(EnvReader(None))
