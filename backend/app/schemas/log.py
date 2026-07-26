import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.log import LogLevel


class LogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: uuid.UUID
    level: LogLevel
    message: str
    metadata: dict = Field(validation_alias="log_metadata")
    created_at: datetime
