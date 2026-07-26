import enum
import uuid

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import Enum, Index, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column


class MemoryScope(str, enum.Enum):
    CONVERSATION = "conversation"  # scoped to a single task's message thread
    TASK = "task"  # scratchpad for one task
    SHARED = "shared"  # shared context across a project's agents
    LONG_TERM = "long_term"  # durable, cross-run knowledge


class Memory(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """
    Scoped key/value memory store.

    `owner_id` is deliberately not a strict foreign key: depending on
    `scope` it points at a task, a project, or (for long_term) a
    project-level namespace, so this table can serve every scope
    without four separate tables. Lookups always go through
    `app.memory.base.MemoryStore`, never direct queries, so a
    vector-DB-backed implementation of that interface can replace
    this table later for `long_term` scope without touching callers.
    """

    __tablename__ = "memory"
    __table_args__ = (
        UniqueConstraint("scope", "owner_id", "key", name="uq_memory_scope_owner_key"),
        Index("ix_memory_scope_owner", "scope", "owner_id"),
    )

    scope: Mapped[MemoryScope] = mapped_column(
        Enum(MemoryScope, name="memory_scope", create_type=False), nullable=False
    )
    owner_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    key: Mapped[str] = mapped_column(String(255), nullable=False)
    value: Mapped[dict] = mapped_column(JSONB, nullable=False)
