import os
import unittest
from unittest.mock import patch

from core.config.env import EnvReader
from core.config.redis import RedisConfig, load_redis_config


class TestRedisConfig(unittest.TestCase):
    """Unit tests for RedisConfig loading."""

    def test_defaults(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            config = load_redis_config(EnvReader(None))

        self.assertEqual(config, RedisConfig())

    def test_loads_from_env(self) -> None:
        env = {
            "REDIS_HOST": "redis.internal",
            "REDIS_PORT": "6380",
            "REDIS_USERNAME": "default",
            "REDIS_PASSWORD": "redis_secret",
            "REDIS_NAME": "2",
            "REDIS_PREFIX": "prod_prefix",
        }
        with patch.dict(os.environ, env, clear=True):
            config = load_redis_config(EnvReader(None))

        self.assertEqual(config.host, "redis.internal")
        self.assertEqual(config.port, 6380)
        self.assertEqual(config.username, "default")
        self.assertEqual(config.password, "redis_secret")
        self.assertEqual(config.name, 2)
        self.assertEqual(config.prefix, "prod_prefix")

    def test_negative_db_raises_value_error(self) -> None:
        with (
            patch.dict(os.environ, {"REDIS_NAME": "-1"}, clear=True),
            self.assertRaises(ValueError),
        ):
            load_redis_config(EnvReader(None))
