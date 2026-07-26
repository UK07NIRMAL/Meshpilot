import enum
import uuid

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship


class AgentType(str, enum.Enum):
    PLANNER = "planner"
    RESEARCH = "research"
    MARKETING = "marketing"
    SALES = "sales"
    FINANCE = "finance"
    REPORT = "report"
    DEVOPS = "devops"


class Agent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "agents"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[AgentType] = mapped_column(
        Enum(AgentType, name="agent_type", create_type=False), nullable=False
    )
    # Free-form per-agent config: model name, temperature, tool allowlist, prompt overrides, etc.
    config: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    project: Mapped["Project"] = relationship(back_populates="agents")
    tasks: Mapped[list["Task"]] = relationship(back_populates="agent")
