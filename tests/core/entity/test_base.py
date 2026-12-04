import unittest
from dataclasses import dataclass

from psycopg import sql

from core.entity.base import Entity


@dataclass(slots=True)
class _Sample(Entity):
    __tablename__ = "sample"
    __pkname__ = "code"

    code: str
    label: str


class TestEntity(unittest.TestCase):
    """SQL metadata must be readable from the entity class itself."""

    def test_table_and_pk_are_identifiers_on_the_class(self) -> None:
        self.assertIsInstance(_Sample.__table__, sql.Identifier)
        self.assertEqual(_Sample.__table__.as_string(), '"sample"')
        self.assertEqual(_Sample.__pk__.as_string(), '"code"')

    def test_columns_follow_dataclass_field_order(self) -> None:
        self.assertEqual(_Sample.__columnnames__, ("code", "label"))
        self.assertEqual(_Sample.__columns__.as_string(), '"code", "label"')

    def test_metadata_is_also_available_on_instances(self) -> None:
        sample = _Sample(code="a", label="b")

        self.assertEqual(sample.__table__.as_string(), '"sample"')
        self.assertEqual(sample.__columnnames__, ("code", "label"))
