import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from core.config.env import EnvReader


class TestEnvReader(unittest.TestCase):
    """Unit tests for EnvReader."""

    def test_missing_file_uses_defaults(self) -> None:
        with (
            patch.dict(os.environ, {}, clear=True),
            TemporaryDirectory() as tmpdir,
        ):
            reader = EnvReader(Path(tmpdir) / ".env")
            self.assertEqual(reader.get_str("MISSING", "fallback"), "fallback")
            self.assertEqual(reader.get_int("MISSING_INT", 42), 42)

    def test_parses_env_file_comments_exports_and_quotes(self) -> None:
        env_content = (
            "# Comment line\n"
            "\n"
            'DOUBLE_QUOTED="hello world"\n'
            "SINGLE_QUOTED='s3cr3t=pass'\n"
            "export EXPORTED_KEY=exported_val\n"
            "MALFORMED_LINE_WITHOUT_EQUALS\n"
            "=empty_key\n"
        )
        with (
            patch.dict(os.environ, {}, clear=True),
            TemporaryDirectory() as tmpdir,
        ):
            env_path = Path(tmpdir) / ".env"
            env_path.write_text(env_content, encoding="utf-8")
            reader = EnvReader(env_path)

        self.assertEqual(reader.get_str("DOUBLE_QUOTED"), "hello world")
        self.assertEqual(reader.get_str("SINGLE_QUOTED"), "s3cr3t=pass")
        self.assertEqual(reader.get_str("EXPORTED_KEY"), "exported_val")

    def test_os_environ_overrides_file(self) -> None:
        with (
            patch.dict(os.environ, {"KEY": "from_env"}, clear=True),
            TemporaryDirectory() as tmpdir,
        ):
            env_path = Path(tmpdir) / ".env"
            env_path.write_text("KEY=from_file\n", encoding="utf-8")
            reader = EnvReader(env_path)
            self.assertEqual(reader.get_str("KEY"), "from_env")

    def test_get_int_validation(self) -> None:
        with (
            patch.dict(
                os.environ, {"BAD": "abc", "LOW": "0", "HIGH": "10"}, clear=True
            ),
            self.assertRaises(ValueError),
        ):
            EnvReader(None).get_int("BAD", 1)

        with (
            patch.dict(os.environ, {"LOW": "0"}, clear=True),
            self.assertRaises(ValueError),
        ):
            EnvReader(None).get_int("LOW", 1, min_value=1)

        with (
            patch.dict(os.environ, {"HIGH": "10"}, clear=True),
            self.assertRaises(ValueError),
        ):
            EnvReader(None).get_int("HIGH", 1, max_value=5)

    def test_get_float_validation(self) -> None:
        with patch.dict(os.environ, {"RATE": "2.5"}, clear=True):
            self.assertEqual(EnvReader(None).get_float("RATE", 1.0), 2.5)

        with (
            patch.dict(os.environ, {"BAD": "nope"}, clear=True),
            self.assertRaises(ValueError),
        ):
            EnvReader(None).get_float("BAD", 1.0)

        with (
            patch.dict(os.environ, {"LOW": "0.0"}, clear=True),
            self.assertRaises(ValueError),
        ):
            EnvReader(None).get_float("LOW", 1.0, min_value=0.1)

        with (
            patch.dict(os.environ, {"HIGH": "10.0"}, clear=True),
            self.assertRaises(ValueError),
        ):
            EnvReader(None).get_float("HIGH", 1.0, max_value=5.0)
