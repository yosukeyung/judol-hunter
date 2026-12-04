import os
import unittest
from unittest.mock import patch

from core.config.database import DatabaseConfig, load_database_config
from core.config.env import EnvReader


class TestDatabaseConfig(unittest.TestCase):
    """Unit tests for DatabaseConfig loading."""

    def test_defaults(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = load_database_config(EnvReader(None))

        self.assertEqual(config, DatabaseConfig())

    def test_loads_from_env(self) -> None:
        env = {
            "DB_HOST": "db.internal",
            "DB_PORT": "5433",
            "DB_USERNAME": "app_user",
            "DB_PASSWORD": "secret",
            "DB_NAME": "judol_db",
        }
        with patch.dict(os.environ, env, clear=True):
            config = load_database_config(EnvReader(None))

        self.assertEqual(config.host, "db.internal")
        self.assertEqual(config.port, 5433)
        self.assertEqual(config.username, "app_user")
        self.assertEqual(config.password, "secret")
        self.assertEqual(config.name, "judol_db")

    def test_loads_pool_sizes_from_their_own_variables(self) -> None:
        env = {
            "DB_POOL_MIN_SIZE": "3",
            "DB_POOL_MAX_SIZE": "12",
            "DB_POOL_MAX_IDLE_S": "30",
        }
        with patch.dict(os.environ, env, clear=True):
            config = load_database_config(EnvReader(None))

        self.assertEqual(config.pool.min_size, 3)
        self.assertEqual(config.pool.max_size, 12)
        self.assertEqual(config.pool.max_idle_s, 30.0)

    def test_invalid_port_raises_value_error(self) -> None:
        with (
            patch.dict(os.environ, {"DB_PORT": "70000"}, clear=True),
            self.assertRaises(ValueError),
        ):
            load_database_config(EnvReader(None))
