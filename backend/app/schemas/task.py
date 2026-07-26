import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.task import TaskStatus


class TaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    workflow_run_id: uuid.UUID
    agent_id: uuid.UUID | None
    parent_task_id: uuid.UUID | None
    title: str
    status: TaskStatus
    input: dict
    output: dict | None
    created_at: datetime
