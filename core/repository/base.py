# Biarin aja, nanti saya pecut ai untuk perbaiki ini

from typing import ClassVar

from psycopg import sql
from psycopg.cursor_async import AsyncCursor
from psycopg.rows import class_row

from core.entities.base import Entity
from infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


class Repository[T: Entity]:
    entity: ClassVar[type[Entity]]

    async def find(self, cursor: AsyncCursor, id: str) -> T | None:
        """Find an entity by its ID.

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

    async def find_all(self, cursor: AsyncCursor) -> list[T]:
        """Retrieve all entities from the database.

        Args:
            cursor: The database cursor to use for the operation.
        """

        logger.info("Getting all entities from %s", self.entity.__tablename__)

        cursor.row_factory = class_row(self.entity)

        query = sql.SQL("SELECT * FROM {}").format(
            sql.Identifier(self.entity.__tablename__),
        )
        await cursor.execute(query, prepare=True)
        rows = await cursor.fetchall()
        return rows

    async def create(self, cursor: AsyncCursor, entity: T) -> T:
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

    async def update(self, cursor: AsyncCursor, entity: T) -> T:
        """Update an entity in the database.

        Args:
            cursor: The database cursor to use for the operation.
            entity: The entity to update.

        Returns:
            The updated entity.
        """

        cols = [
            col
            for col in entity.__dict__
            if not (col == "id" and getattr(entity, col) is None)
        ]

        q = sql.SQL("UPDATE {} SET {} WHERE id = %s").format(
            sql.Identifier(entity.__tablename__),
            sql.SQL(", ").join(
                sql.SQL("{} = {}").format(
                    sql.Identifier(col), sql.Placeholder()
                )
                for col in cols
            ),
        )

    async def delete(self, cursor: AsyncCursor, id: str) -> None:
        """Delete an entity from the database by its ID.

        Args:
            cursor: The database cursor to use for the operation.
            id: The ID of the entity to delete.
        """

        logger.info(
            "Deleting entity from %s with ID: %s", self.entity.__tablename__, id
        )

        query = sql.SQL("DELETE FROM {} WHERE id = %s").format(
            sql.Identifier(self.entity.__tablename__),
        )
        await cursor.execute(query, (id,), prepare=True)
