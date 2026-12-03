import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from core.config.app import AppConfig, load_config
from core.config.database import DatabaseConfig
from core.config.http import HttpClientConfig
from core.config.redis import RedisConfig


class TestAppConfig(unittest.TestCase):
    """Unit tests for top-level load_config."""

    def test_defaults_when_env_and_file_missing(self) -> None:
        with (
            patch.dict(os.environ, {}, clear=True),
            TemporaryDirectory() as tmpdir,
        ):
            config = load_config(env_file=Path(tmpdir) / ".env")

        self.assertEqual(
            config,
            AppConfig(
                database=DatabaseConfig(),
                redis=RedisConfig(),
                http=HttpClientConfig(),
            ),
        )

    def test_os_environ_overrides_env_file(self) -> None:
        env_content = "DB_HOST=from_file\nDB_PORT=5432\nREDIS_HOST=file_redis\n"
        overrides = {
            "DB_HOST": "from_os_env",
            "DB_PORT": "6432",
            "REDIS_NAME": "5",
        }
        with (
            patch.dict(os.environ, overrides, clear=True),
            TemporaryDirectory() as tmpdir,
        ):
            env_path = Path(tmpdir) / ".env"
            env_path.write_text(env_content, encoding="utf-8")
            config = load_config(env_file=env_path)

        self.assertEqual(config.database.host, "from_os_env")
        self.assertEqual(config.database.port, 6432)
        self.assertEqual(config.redis.host, "file_redis")
        self.assertEqual(config.redis.name, 5)
