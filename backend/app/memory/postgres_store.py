import uuid

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.memory.base import MemoryStore
from app.models.memory import Memory, MemoryScope


class PostgresMemoryStore(MemoryStore):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get(self, *, scope: MemoryScope, owner_id: uuid.UUID, key: str) -> dict | None:
        result = await self.session.execute(
            select(Memory).where(
                Memory.scope == scope, Memory.owner_id == owner_id, Memory.key == key
            )
        )
        row = result.scalar_one_or_none()
        return row.value if row is not None else None

    async def set(self, *, scope: MemoryScope, owner_id: uuid.UUID, key: str, value: dict) -> None:
        stmt = insert(Memory).values(scope=scope, owner_id=owner_id, key=key, value=value)
        stmt = stmt.on_conflict_do_update(
            index_elements=[Memory.scope, Memory.owner_id, Memory.key],
            set_={"value": value},
        )
        await self.session.execute(stmt)
        await self.session.commit()

    async def list_keys(self, *, scope: MemoryScope, owner_id: uuid.UUID) -> list[str]:
        result = await self.session.execute(
            select(Memory.key).where(Memory.scope == scope, Memory.owner_id == owner_id)
        )
        return [row[0] for row in result.all()]

    async def delete(self, *, scope: MemoryScope, owner_id: uuid.UUID, key: str) -> None:
        result = await self.session.execute(
            select(Memory).where(
                Memory.scope == scope, Memory.owner_id == owner_id, Memory.key == key
            )
        )
        row = result.scalar_one_or_none()
        if row is not None:
            await self.session.delete(row)
            await self.session.commit()
