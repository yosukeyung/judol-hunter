import io
import logging
import unittest

from core.config.logging import LoggingConfig
from infrastructure.logging.logger import configure_logging, get_logger


class TestLogger(unittest.TestCase):
    """Unit tests for logging infrastructure."""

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

    def test_configure_logging_sets_level_and_formats_output(self) -> None:
        stream = io.StringIO()
        configure_logging(LoggingConfig(level="DEBUG"), stream=stream)

        logger = get_logger("test.logger.debug")
        logger.debug("debug message")

        output = stream.getvalue()
        self.assertEqual(logging.getLogger().level, logging.DEBUG)
        self.assertIn("DEBUG test.logger.debug: debug message", output)

    def test_configure_logging_defaults_to_info(self) -> None:
        stream = io.StringIO()
        configure_logging(stream=stream)

        logger = get_logger("test.logger.info")
        logger.debug("hidden debug")
        logger.info("visible info")

        output = stream.getvalue()
        self.assertEqual(logging.getLogger().level, logging.INFO)
        self.assertNotIn("hidden debug", output)
        self.assertIn("INFO test.logger.info: visible info", output)

    def test_configure_logging_invalid_level_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            configure_logging(LoggingConfig(level="invalid"))

    def test_get_logger_returns_named_logger(self) -> None:
        logger = get_logger("custom.component")
        self.assertIs(logger, logging.getLogger("custom.component"))
