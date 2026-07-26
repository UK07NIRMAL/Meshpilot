import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.task import Task


class TaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        *,
        workflow_run_id: uuid.UUID,
        title: str,
        agent_id: uuid.UUID | None = None,
        parent_task_id: uuid.UUID | None = None,
        input: dict | None = None,
    ) -> Task:
        task = Task(
            workflow_run_id=workflow_run_id,
            title=title,
            agent_id=agent_id,
            parent_task_id=parent_task_id,
            input=input or {},
        )
        self.session.add(task)
        await self.session.flush()
        return task

    async def list_for_run(self, workflow_run_id: uuid.UUID) -> list[Task]:
        """Returns every task for a run, root tasks first, in creation order."""
        result = await self.session.execute(
            select(Task)
            .where(Task.workflow_run_id == workflow_run_id)
            .options(selectinload(Task.agent))
            .order_by(Task.created_at.asc())
        )
        return list(result.scalars().all())

    async def get_root(self, workflow_run_id: uuid.UUID) -> Task | None:
        result = await self.session.execute(
            select(Task).where(
                Task.workflow_run_id == workflow_run_id, Task.parent_task_id.is_(None)
            )
        )
        return result.scalar_one_or_none()
