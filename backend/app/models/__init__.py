"""
Importing this module registers every mapped class on `Base.metadata`
and in the SQLAlchemy mapper registry. Alembic's env.py imports this
module (not individual model files) so autogenerate always sees the
full schema, and any module that needs `Base.metadata` for DDL should
import from here too.
"""

from app.models.base import Base
from app.models.user import User, UserRole
from app.models.project import Project
from app.models.agent import Agent, AgentType
from app.models.workflow_run import WorkflowRun, WorkflowStatus
from app.models.task import Task, TaskStatus
from app.models.message import Message, MessageRole
from app.models.memory import Memory, MemoryScope
from app.models.log import Log, LogLevel
from app.models.approval import Approval, ApprovalStatus
from app.models.notification import Notification

__all__ = [
    "Base",
    "User",
    "UserRole",
    "Project",
    "Agent",
    "AgentType",
    "WorkflowRun",
    "WorkflowStatus",
    "Task",
    "TaskStatus",
    "Message",
    "MessageRole",
    "Memory",
    "MemoryScope",
    "Log",
    "LogLevel",
    "Approval",
    "ApprovalStatus",
    "Notification",
]
