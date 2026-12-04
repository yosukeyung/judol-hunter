import asyncio
import unittest
from dataclasses import dataclass
from typing import Any
from unittest.mock import AsyncMock, MagicMock

from core.entity.base import Entity
from core.repository.base import Repository


@dataclass(slots=True)
class _Sample(Entity):
    __tablename__ = "sample"
    __pkname__ = "code"

    code: str
    label: str
    score: int


class _SampleRepository(Repository[_Sample]):
    _entity = _Sample


def _make_repository() -> tuple[_SampleRepository, AsyncMock]:
    cursor = AsyncMock()
    cursor.rowcount = 1
    cursor_cm = MagicMock()
    cursor_cm.__aenter__.return_value = cursor
    connection = MagicMock()
    connection.cursor.return_value = cursor_cm
    tx_manager = MagicMock()
    tx_manager.get_connection.return_value = connection
    return _SampleRepository(tx_manager), cursor


def _executed(cursor: AsyncMock) -> tuple[str, Any]:
    query, params = cursor.execute.await_args.args[:2]
    return query.as_string(), params


class TestRepository(unittest.TestCase):
    """Unit tests for the generic Repository SQL builder."""

    def test_find_uses_table_and_primary_key(self) -> None:
        repository, cursor = _make_repository()

        asyncio.run(repository.find("abc"))

        query, params = _executed(cursor)
        self.assertEqual(query, 'SELECT * FROM "sample" WHERE "code" = %s')
        self.assertEqual(params, ("abc",))

    def test_update_keeps_columns_aligned_with_values(self) -> None:
        repository, cursor = _make_repository()

        asyncio.run(repository.update("abc", score=7, label="new"))

        query, params = _executed(cursor)
        self.assertEqual(
            query,
            'UPDATE "sample" SET "score" = %s, "label" = %s '
            'WHERE "code" = %s RETURNING "code", "label", "score"',
        )
        self.assertEqual(params, [7, "new", "abc"])

    def test_update_rejects_unknown_fields(self) -> None:
        repository, _ = _make_repository()

        with self.assertRaises(AttributeError):
            asyncio.run(repository.update("abc", missing=1))

    def test_find_by_builds_null_and_value_filters(self) -> None:
        repository, cursor = _make_repository()

        asyncio.run(repository.find_by(label=None, score=3))

        query, params = _executed(cursor)
        self.assertEqual(
            query,
            'SELECT "code", "label", "score" FROM "sample" '
            'WHERE "label" IS NULL AND "score" = %s',
        )
        self.assertEqual(params, [3])

    def test_create_inserts_every_column(self) -> None:
        repository, cursor = _make_repository()

        asyncio.run(repository.create(_Sample("abc", "x", 1)))

        query, params = _executed(cursor)
        self.assertEqual(
            query,
            'INSERT INTO "sample" ("code", "label", "score") '
            'VALUES (%s, %s, %s) RETURNING "code", "label", "score"',
        )
        self.assertEqual(params, ["abc", "x", 1])

    def test_bulk_create_with_no_entities_skips_query(self) -> None:
        repository, cursor = _make_repository()

        self.assertEqual(asyncio.run(repository.bulk_create([])), [])
        cursor.execute.assert_not_awaited()

    def test_delete_reports_affected_rows(self) -> None:
        repository, cursor = _make_repository()

        self.assertTrue(asyncio.run(repository.delete("abc")))

        query, params = _executed(cursor)
        self.assertEqual(query, 'DELETE FROM "sample" WHERE "code" = %s')
        self.assertEqual(params, ["abc"])
