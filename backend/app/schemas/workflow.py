import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.workflow_run import WorkflowStatus


class WorkflowRunCreate(BaseModel):
    project_id: uuid.UUID
    goal: str = Field(min_length=1, max_length=5000)


class WorkflowRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    goal: str
    status: WorkflowStatus
    started_at: datetime | None
    completed_at: datetime | None
    created_at: datetime
