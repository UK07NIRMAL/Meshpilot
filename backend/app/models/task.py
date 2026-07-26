import enum
import uuid

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship


class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"  # e.g. waiting on an approval
    COMPLETED = "completed"
    FAILED = "failed"


class Task(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """
    A single unit of work inside a workflow run.

    `parent_task_id` makes the Planner's decomposition tree a native
    self-join: the root task is the goal itself, its children are the
    subtasks delegated to specialist agents, and so on. Querying
    `parent_task_id IS NULL` for a run gives the root; a recursive CTE
    gives the full tree.
    """

    __tablename__ = "tasks"

    workflow_run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("workflow_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    agent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    parent_task_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tasks.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    status: Mapped[TaskStatus] = mapped_column(
        Enum(TaskStatus, name="task_status", create_type=False),
        default=TaskStatus.PENDING,
        nullable=False,
        index=True,
    )
    input: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    output: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

    workflow_run: Mapped["WorkflowRun"] = relationship(back_populates="tasks")
    agent: Mapped["Agent | None"] = relationship(back_populates="tasks")
    parent_task: Mapped["Task | None"] = relationship(
        remote_side="Task.id", back_populates="subtasks"
    )
    subtasks: Mapped[list["Task"]] = relationship(
        back_populates="parent_task", cascade="all, delete-orphan"
    )
    messages: Mapped[list["Message"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )
    approvals: Mapped[list["Approval"]] = relationship(
        back_populates="task", cascade="all, delete-orphan"
    )
