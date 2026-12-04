from types import TracebackType
from typing import Self

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg.rows import DictRow, dict_row
from psycopg_pool import AsyncConnectionPool

from core.config.database import DatabaseConfig
from infrastructure.db.tx_manager import TxManager


def build_conninfo(config: DatabaseConfig) -> str:
    """Build a libpq connection string with every value safely quoted."""
    return make_conninfo(
        host=config.host,
        port=config.port,
        user=config.username,
        password=config.password,
        dbname=config.name,
    )


class PostgresSQLClient:
    def __init__(self, config: DatabaseConfig) -> None:
        self._pool = AsyncConnectionPool[psycopg.AsyncConnection[DictRow]](
            conninfo=build_conninfo(config),
            min_size=config.pool.min_size,
            max_size=config.pool.max_size,
            max_idle=config.pool.max_idle_s,
            open=False,
            kwargs={"row_factory": dict_row},
        )
        self._tx = TxManager(source=self._pool)

    async def open(self) -> None:
        await self._pool.open()
        await self._pool.wait()

    async def close(self) -> None:
        await self._pool.close()

    async def __aenter__(self) -> Self:
        await self.open()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self._pool.close()

    @property
    def tx(self) -> TxManager:
        return self._tx
