import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.log import Log, LogLevel


class LogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self, *, workflow_run_id: uuid.UUID, level: LogLevel, message: str, metadata: dict | None = None
    ) -> Log:
        log = Log(workflow_run_id=workflow_run_id, level=level, message=message, log_metadata=metadata or {})
        self.session.add(log)
        await self.session.flush()
        return log

    async def list_for_run(self, workflow_run_id: uuid.UUID) -> list[Log]:
        result = await self.session.execute(
            select(Log).where(Log.workflow_run_id == workflow_run_id).order_by(Log.created_at.asc())
        )
        return list(result.scalars().all())
