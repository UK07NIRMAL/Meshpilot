import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.workflow_run import WorkflowRun
from app.repositories.log_repository import LogRepository
from app.repositories.workflow_run_repository import WorkflowRunRepository
from app.services.task_service import TaskService


class WorkflowService:
    """
    As of Milestone 11, this service only creates the run row and
    answers reads — actually executing the graph and persisting task
    status incrementally happens in `app.services.workflow_execution`,
    run as a FastAPI background task so `POST /workflows` returns
    immediately instead of blocking on the full agent pipeline (see
    Milestones 6-9's history in this file for the old synchronous
    approach, before it was replaced).
    """

    def __init__(self, session: AsyncSession):
        self.session = session
        self.runs = WorkflowRunRepository(session)
        self.tasks = TaskService(session)
        self.logs = LogRepository(session)

    async def start_run(self, *, project_id: uuid.UUID, goal: str) -> WorkflowRun:
        run = await self.runs.create(project_id=project_id, goal=goal)
        await self.session.commit()
        await self.session.refresh(run)
        return run

    async def get_run(self, run_id: uuid.UUID) -> WorkflowRun:
        run = await self.runs.get_by_id(run_id)
        if run is None:
            raise NotFoundError("Workflow run not found.")
        return run

    async def list_for_project(self, project_id: uuid.UUID) -> list[WorkflowRun]:
        return await self.runs.list_for_project(project_id)

    async def list_tasks(self, run_id: uuid.UUID):
        await self.get_run(run_id)  # 404s cleanly if the run doesn't exist
        return await self.tasks.tasks.list_for_run(run_id)

    async def get_report(self, run_id: uuid.UUID) -> str | None:
        await self.get_run(run_id)
        root_task = await self.tasks.tasks.get_root(run_id)
        if root_task is None or root_task.output is None:
            return None
        return root_task.output.get("content")

    async def get_logs(self, run_id: uuid.UUID):
        await self.get_run(run_id)
        return await self.logs.list_for_run(run_id)
