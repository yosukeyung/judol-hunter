import logging
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from core.config.bootstrap import bootstrap


class TestBootstrap(unittest.TestCase):
    """Unit tests for application bootstrap."""

    def setUp(self) -> None:
        root = logging.getLogger()
        self._original_level = root.level
        self._original_handlers = list(root.handlers)

    def tearDown(self) -> None:
        root = logging.getLogger()
        for handler in list(root.handlers):
            root.removeHandler(handler)
            handler.close()
        for handler in self._original_handlers:
            root.addHandler(handler)
        root.setLevel(self._original_level)

    def test_bootstrap_loads_config_and_configures_logging(self) -> None:
        with (
            patch.dict(os.environ, {"LOG_LEVEL": "debug"}, clear=True),
            TemporaryDirectory() as tmpdir,
        ):
            env_path = Path(tmpdir) / ".env"
            env_path.write_text("REDIS_PREFIX=test_prefix\n", encoding="utf-8")
            config = bootstrap(env_file=env_path)

        self.assertEqual(config.logging.level, "DEBUG")
        self.assertEqual(config.redis.prefix, "test_prefix")
        self.assertEqual(logging.getLogger().level, logging.DEBUG)

    def test_bootstrap_raises_on_invalid_config(self) -> None:
        with (
            patch.dict(os.environ, {"LOG_LEVEL": "invalid"}, clear=True),
            self.assertRaises(ValueError),
        ):
            bootstrap(env_file=None)
