import enum
import uuid

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import Enum, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship


class LogLevel(str, enum.Enum):
    DEBUG = "debug"
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class Log(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "logs"

    workflow_run_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("workflow_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    level: Mapped[LogLevel] = mapped_column(
        Enum(LogLevel, name="log_level", create_type=False), nullable=False, index=True
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    # Attribute named `log_metadata` because `metadata` is reserved on Declarative models;
    # the actual DB column is still named `metadata`.
    log_metadata: Mapped[dict] = mapped_column(
        "metadata", JSONB, default=dict, nullable=False
    )

    workflow_run: Mapped["WorkflowRun"] = relationship(back_populates="logs")
