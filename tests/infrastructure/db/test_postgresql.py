import unittest
from unittest.mock import patch

from psycopg.conninfo import conninfo_to_dict

from core.config.database import DatabaseConfig, DatabasePoolConfig
from infrastructure.db.postgresql import PostgresSQLClient, build_conninfo


class TestPostgresSQLClient(unittest.TestCase):
    def test_conninfo_quotes_special_characters(self) -> None:
        config = DatabaseConfig(
            host="db.internal",
            port=6543,
            username="app",
            password="p@ss w:rd/'x",
            name="judol",
        )

        params = conninfo_to_dict(build_conninfo(config))

        self.assertEqual(
            params,
            {
                "host": "db.internal",
                "port": "6543",
                "user": "app",
                "password": "p@ss w:rd/'x",
                "dbname": "judol",
            },
        )

    def test_pool_uses_conninfo_and_pool_settings(self) -> None:
        config = DatabaseConfig(
            pool=DatabasePoolConfig(min_size=1, max_size=9, max_idle_s=15)
        )

        with patch(
            "infrastructure.db.postgresql.AsyncConnectionPool"
        ) as mock_pool:
            PostgresSQLClient(config)

        # The pool class is subscripted (``AsyncConnectionPool[...]``) first.
        kwargs = mock_pool.__getitem__.return_value.call_args.kwargs
        self.assertEqual(kwargs["conninfo"], build_conninfo(config))
        self.assertEqual(kwargs["min_size"], 1)
        self.assertEqual(kwargs["max_size"], 9)
        self.assertEqual(kwargs["max_idle"], 15)
        self.assertFalse(kwargs["open"])
