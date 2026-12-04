from abc import ABC
from dataclasses import Field, fields
from typing import Any, ClassVar

from psycopg import sql


class _classproperty:
    """Read-only property that works on the class itself (User.__columns__)."""

    def __init__(self, fget: Any) -> None:
        self.fget = fget

    def __get__(self, obj: Any, owner: type) -> Any:
        return self.fget(owner)


class Entity(ABC):
    """Base class for dataclass entities persisted by ``Repository``.

    SQL metadata is exposed as class-level properties because repositories
    only hold the entity *type*, never an instance.
    """

    __tablename__: ClassVar[str]
    __pkname__: ClassVar[str]
    __dataclass_fields__: ClassVar[dict[str, Field[Any]]]

    @_classproperty
    def __table__(cls) -> sql.Identifier:
        return sql.Identifier(cls.__tablename__)

    @_classproperty
    def __pk__(cls) -> sql.Identifier:
        return sql.Identifier(cls.__pkname__)

    @_classproperty
    def __columnnames__(cls) -> tuple[str, ...]:
        return tuple(f.name for f in fields(cls))

    @_classproperty
    def __columns__(cls) -> sql.Composable:
        return sql.SQL(", ").join(map(sql.Identifier, cls.__columnnames__))
