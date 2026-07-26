import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.agent import AgentType


class AgentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    project_id: uuid.UUID
    name: str
    type: AgentType
    created_at: datetime
