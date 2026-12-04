from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from contextvars import ContextVar
from typing import TYPE_CHECKING

import psycopg

if TYPE_CHECKING:
    from psycopg_pool import AsyncConnectionPool


class TxManager[T]:
    def __init__(
        self,
        source: psycopg.AsyncConnection[T]
        | AsyncConnectionPool[psycopg.AsyncConnection[T]],
    ) -> None:
        self._source = source
        self._current: ContextVar[psycopg.AsyncConnection[T] | None] = (
            ContextVar(f"tx_connection_{id(self)}", default=None)
        )

    @asynccontextmanager
    async def run(self) -> AsyncGenerator[None]:
        connection = self._current.get()

        if connection:
            async with connection.transaction():
                yield
            return

        async with self._acquire() as conn, conn.transaction():
            token = self._current.set(conn)
            try:
                yield
            finally:
                self._current.reset(token)

    @asynccontextmanager
    async def _acquire(self) -> AsyncGenerator[psycopg.AsyncConnection[T]]:
        if hasattr(self._source, "connection"):
            async with self._source.connection() as conn:  # type: ignore[union-attr]
                yield conn
            return

        yield self._source  # type: ignore[misc]

    def get_connection(self) -> psycopg.AsyncConnection[T]:
        connection = self._current.get()
        if not connection:
            raise RuntimeError(
                "No active transaction: wrap the call in `async with tx.transaction():`"
            )
        return connection
