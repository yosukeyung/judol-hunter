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
    __tablename__: ClassVar[str]
    __pkname__: ClassVar[str]
    __dataclass_fields__: ClassVar[dict[str, Field[Any]]]

    @property
    def __table__(self) -> sql.Identifier:
        return sql.Identifier(self.__tablename__)

    @property
    def __pk__(self) -> sql.Identifier:
        return sql.Identifier(self.__pkname__)

    @_classproperty
    def __columnnames__(self) -> tuple[str, ...]:
        return tuple(f.name for f in fields(self))

    @property
    def __columns__(self) -> sql.Composable:
        return sql.SQL(", ").join(map(sql.Identifier, self.__columnnames__))
