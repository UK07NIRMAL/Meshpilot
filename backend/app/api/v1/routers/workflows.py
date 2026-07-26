import uuid

from fastapi import APIRouter, BackgroundTasks, status

from app.api.v1.deps import CurrentUser, DbSession
from app.schemas.log import LogRead
from app.schemas.task import TaskRead
from app.schemas.workflow import WorkflowRunCreate, WorkflowRunRead
from app.services.workflow_execution import execute_workflow_run
from app.services.workflow_service import WorkflowService

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.get("", response_model=list[WorkflowRunRead])
async def list_workflows(project_id: uuid.UUID, db: DbSession, current_user: CurrentUser) -> list[WorkflowRunRead]:
    service = WorkflowService(db)
    return await service.list_for_project(project_id)


@router.post("", response_model=WorkflowRunRead, status_code=status.HTTP_201_CREATED)
async def start_workflow(
    payload: WorkflowRunCreate,
    db: DbSession,
    current_user: CurrentUser,
    background_tasks: BackgroundTasks,
) -> WorkflowRunRead:
    """
    Creates the run row and schedules its execution as a background
    task (Milestone 11) — the response comes back immediately with
    status `pending`, and `GET /workflows/{id}` /
    `GET /workflows/{id}/tasks` reflect progress as the background
    task persists it incrementally, node by node.
    """
    service = WorkflowService(db)
    run = await service.start_run(project_id=payload.project_id, goal=payload.goal)
    background_tasks.add_task(
        execute_workflow_run, workflow_run_id=run.id, project_id=payload.project_id, goal=payload.goal
    )
    return run


@router.get("/{run_id}", response_model=WorkflowRunRead)
async def get_workflow(run_id: uuid.UUID, db: DbSession, current_user: CurrentUser) -> WorkflowRunRead:
    service = WorkflowService(db)
    return await service.get_run(run_id)


@router.get("/{run_id}/tasks", response_model=list[TaskRead])
async def get_workflow_tasks(
    run_id: uuid.UUID, db: DbSession, current_user: CurrentUser
) -> list[TaskRead]:
    """Returns the Planner's decomposition tree for this run: the root task (the goal) plus every subtask."""
    service = WorkflowService(db)
    return await service.list_tasks(run_id)


@router.get("/{run_id}/report")
async def get_workflow_report(run_id: uuid.UUID, db: DbSession, current_user: CurrentUser) -> dict:
    """Returns the Report agent's final synthesized deliverable, if the run has completed."""
    service = WorkflowService(db)
    report = await service.get_report(run_id)
    return {"report": report}


@router.get("/{run_id}/logs", response_model=list[LogRead])
async def get_workflow_logs(run_id: uuid.UUID, db: DbSession, current_user: CurrentUser) -> list[LogRead]:
    """Returns the structured activity log for this run, in chronological order."""
    service = WorkflowService(db)
    return await service.get_logs(run_id)
