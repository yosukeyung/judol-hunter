from typing import Any

from psycopg import sql
from psycopg.rows import class_row

from core.entity.base import Entity
from infrastructure.db.tx_manager import TxManager
from infrastructure.logging.logger import get_logger

logger = get_logger(__name__)


class Repository[T: Entity]:
    _entity: type[T]

    def __init__(self, tx_manager: TxManager) -> None:
        self._tx_manager = tx_manager

    async def find(self, pk: Any) -> T | None:
        """Find an entity by its ID.

        Args:
            pk: The PK of the entity to retrieve.

        Returns:
            The entity with the specified ID or None if not found.
        """

        logger.info(
            "Finding entity from %s with PK: %s", self._entity.__tablename__, pk
        )

        query = sql.SQL("SELECT * FROM {} WHERE {} = %s").format(
            self._entity.__table__, self._entity.__pk__
        )
        async with self._tx_manager.get_connection().cursor(
            row_factory=class_row(self._entity)
        ) as cursor:
            await cursor.execute(query, (pk,), prepare=True)
            return await cursor.fetchone()

    async def find_all(self) -> list[T]:
        """Retrieve all entities from the database.

        Returns:
            All entities from the database.
        """

        logger.info("Finding all entities from %s", self._entity.__tablename__)

        query = sql.SQL("SELECT * FROM {}").format(self._entity.__table__)
        async with self._tx_manager.get_connection().cursor(
            row_factory=class_row(self._entity)
        ) as cursor:
            await cursor.execute(query, prepare=True)
            return await cursor.fetchall()

    async def find_by(self, **criteria: Any) -> list[T]:
        """Retrieve all matching criteria entities from the database.

        Args:
            criteria: The given criteria for database query.

        Returns:
            All entities matching criteria.
        """

        logger.info(
            "Finding entities from %s with criteria %s",
            self._entity.__tablename__,
            criteria,
        )

        parts: list[sql.Composable] = []
        params: list[Any] = []
        for name, value in criteria.items():
            if name not in self._entity.__columnnames__:
                raise AttributeError(
                    f"{self._entity.__name__} has no field '{name}'"
                )
            col = sql.Identifier(name)
            if value is None:
                parts.append(sql.SQL("{} IS NULL").format(col))
            else:
                parts.append(sql.SQL("{} = %s").format(col))
                params.append(value)

        where = (
            sql.SQL(" WHERE ") + sql.SQL(" AND ").join(parts)
            if parts
            else sql.SQL("")
        )
        query = (
            sql.SQL("SELECT {} FROM {}").format(
                self._entity.__columns__, self._entity.__table__
            )
            + where
        )

        async with self._tx_manager.get_connection().cursor(
            row_factory=class_row(self._entity)
        ) as cur:
            await cur.execute(query, params)
            return await cur.fetchall()

    async def create(self, entity: T) -> T:
        """Create an entity in the database.

        Args:
            entity: The entity to create.

        Returns:
            The saved entity.
        """

        logger.info(
            "Creating new entry for entity in %s", self._entity.__tablename__
        )

        data = {c: getattr(entity, c) for c in self._entity.__columnnames__}

        query = sql.SQL("INSERT INTO {} ({}) VALUES ({}) RETURNING {}").format(
            self._entity.__table__,
            sql.SQL(", ").join(map(sql.Identifier, data)),
            sql.SQL(", ").join(sql.Placeholder() * len(data)),
            self._entity.__columns__,
        )
        async with self._tx_manager.get_connection().cursor(
            row_factory=class_row(self._entity)
        ) as cursor:
            await cursor.execute(query, list(data.values()), prepare=True)
            return await cursor.fetchone()  # type: ignore[return-value]

    async def bulk_create(self, entities: list[T]) -> list[T]:
        """Bulk creating entities in a database.

        Args:
            entities: The entities to create.

        Returns:
            The created entities from the database.
        """

        if not entities:
            return []

        logger.info(
            "Bulk creating %d entities in %s",
            len(entities),
            self._entity.__tablename__,
        )

        columns = list(self._entity.__columnnames__)
        row_placeholders = (
            sql.SQL("(")
            + sql.SQL(", ").join(sql.Placeholder() * len(columns))
            + sql.SQL(")")
        )
        params = [getattr(entity, c) for entity in entities for c in columns]

        query = sql.SQL("INSERT INTO {} ({}) VALUES {} RETURNING {}").format(
            self._entity.__table__,
            sql.SQL(", ").join(map(sql.Identifier, columns)),
            sql.SQL(", ").join([row_placeholders] * len(entities)),
            self._entity.__columns__,
        )

        async with self._tx_manager.get_connection().cursor(
            row_factory=class_row(self._entity)
        ) as cursor:
            await cursor.execute(query, params, prepare=True)
            return await cursor.fetchall()

    async def update(self, pk: Any, **changes: Any) -> T | None:
        """Update an entity in the database.

        Args:
            pk: The PK of the entity to update.
            changes: The attribute changes to update.

        Returns:
            The updated entity.
        """

        logger.info(
            "Updating entity from %s with PK: %s",
            self._entity.__tablename__,
            pk,
        )

        if not changes:
            return await self.find(pk)

        for change in changes:
            if change not in self._entity.__columnnames__:
                raise AttributeError(
                    f"{self._entity.__name__} has no field '{change}'"
                )

        # Assignments must follow ``changes`` order so they line up with the
        # positional parameters built from ``changes.values()`` below.
        assignments = [
            sql.SQL("{} = %s").format(sql.Identifier(change))
            for change in changes
        ]
        query = sql.SQL("UPDATE {} SET {} WHERE {} = %s RETURNING {}").format(
            self._entity.__table__,
            sql.SQL(", ").join(assignments),
            self._entity.__pk__,
            self._entity.__columns__,
        )
        async with self._tx_manager.get_connection().cursor(
            row_factory=class_row(self._entity)
        ) as cursor:
            await cursor.execute(query, [*changes.values(), pk])
            return await cursor.fetchone()

    async def delete(self, pk: Any) -> bool:
        """Delete an entity from the database by its ID.

        Args:
            pk: The PK of the entity to delete.

        Returns:
            The indication if deletation success.
        """

        logger.info(
            "Deleting entity from %s with PK: %s",
            self._entity.__tablename__,
            pk,
        )

        query = sql.SQL("DELETE FROM {} WHERE {} = %s").format(
            self._entity.__table__, self._entity.__pk__
        )

        async with self._tx_manager.get_connection().cursor() as cursor:
            await cursor.execute(query, [pk])
            return cursor.rowcount > 0
