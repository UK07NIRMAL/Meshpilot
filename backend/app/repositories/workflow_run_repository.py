import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.workflow_run import WorkflowRun


class WorkflowRunRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, *, project_id: uuid.UUID, goal: str) -> WorkflowRun:
        run = WorkflowRun(project_id=project_id, goal=goal)
        self.session.add(run)
        await self.session.flush()
        return run

    async def get_by_id(self, run_id: uuid.UUID) -> WorkflowRun | None:
        return await self.session.get(WorkflowRun, run_id)

    async def list_for_project(self, project_id: uuid.UUID) -> list[WorkflowRun]:
        result = await self.session.execute(
            select(WorkflowRun)
            .where(WorkflowRun.project_id == project_id)
            .order_by(WorkflowRun.created_at.desc())
        )
        return list(result.scalars().all())
