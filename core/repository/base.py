from typing import ClassVar

from psycopg import sql
from psycopg.cursor_async import AsyncCursor
from psycopg.rows import class_row

from core.entities.base import BaseEntity
from core.logging.logger import get_logger

logger = get_logger(__file__)


class BaseRepository[T: BaseEntity]:
    entity: ClassVar[type[BaseEntity]]

    async def get(self, cursor: AsyncCursor, id: str) -> T | None:
        """Get an entity by its ID.

        Args:
            cursor: The database cursor to use for the operation.
            id: The ID of the entity to retrieve.

        Returns:
            The entity with the specified ID or None if not found.
        """

        logger.info(
            "Getting entity from %s with ID: %s", self.entity.__tablename__, id
        )

        cursor.row_factory = class_row(self.entity)

        query = sql.SQL("SELECT * FROM {} WHERE id = %s").format(
            sql.Identifier(self.entity.__tablename__),
        )
        await cursor.execute(query, (id,), prepare=True)
        row = await cursor.fetchone()

    def save(self, cursor: AsyncCursor, entity: T) -> T:
        """Save an entity to the database.

        Args:
            cursor: The database cursor to use for the operation.
            entity: The entity to save.

        Returns:
            The saved entity.
        """

        cols = [
            col
            for col in entity.__dict__
            if not (col == "id" and getattr(entity, col) is None)
        ]

        q = sql.SQL("INSERT INTO {} ({}) VALUES ({})").format(
            sql.Identifier(entity.__tablename__),
            sql.SQL(", ").join(map(sql.Identifier, cols)),
            sql.SQL(", ").join(sql.Placeholder() * len(entity.__dict__)),
            sql.SQL(", ").join(map(sql.Identifier, entity.__dict__.keys())),
        )
