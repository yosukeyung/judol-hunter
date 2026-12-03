import os
import unittest
from unittest.mock import patch

from core.config.env import EnvReader
from core.config.result_submit import (
    ResultSubmitConfig,
    load_result_submit_config,
)


class TestResultSubmitConfig(unittest.TestCase):
    """Unit tests for ResultSubmitConfig loading."""

    def test_defaults(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = load_result_submit_config(EnvReader(None))

        self.assertEqual(config, ResultSubmitConfig())

    def test_loads_from_env(self) -> None:
        env = {
            "RESULT_SUBMIT_BATCH_SIZE": "50",
            "RESULT_SUBMIT_COOLDOWN_S": "1.5",
        }
        with patch.dict(os.environ, env, clear=True):
            config = load_result_submit_config(EnvReader(None))

        self.assertEqual(config.batch_size, 50)
        self.assertEqual(config.cooldown_s, 1.5)

    def test_invalid_values_raise_value_error(self) -> None:
        with (
            patch.dict(
                os.environ, {"RESULT_SUBMIT_BATCH_SIZE": "0"}, clear=True
            ),
            self.assertRaises(ValueError),
        ):
            load_result_submit_config(EnvReader(None))

        with (
            patch.dict(
                os.environ, {"RESULT_SUBMIT_COOLDOWN_S": "-1"}, clear=True
            ),
            self.assertRaises(ValueError),
        ):
            load_result_submit_config(EnvReader(None))
