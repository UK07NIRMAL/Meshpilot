"""
MemoryStore interface.

Agents and services read/write memory through this interface, never
with raw SQL against the `memory` table. That's what lets
`long_term` scope move to a vector-DB-backed implementation later
without touching any caller.
"""

import uuid
from abc import ABC, abstractmethod

from app.models.memory import MemoryScope


class MemoryStore(ABC):
    @abstractmethod
    async def get(self, *, scope: MemoryScope, owner_id: uuid.UUID, key: str) -> dict | None: ...

    @abstractmethod
    async def set(self, *, scope: MemoryScope, owner_id: uuid.UUID, key: str, value: dict) -> None: ...

    @abstractmethod
    async def list_keys(self, *, scope: MemoryScope, owner_id: uuid.UUID) -> list[str]: ...

    @abstractmethod
    async def delete(self, *, scope: MemoryScope, owner_id: uuid.UUID, key: str) -> None: ...
