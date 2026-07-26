"""
Background execution of a workflow run.

This runs as a FastAPI BackgroundTask, which Starlette executes only
after the response has been sent and the request's own DB session
dependency has already closed — so this opens its own session rather
than reusing one passed in from a router. That's also what makes
`POST /workflows` return immediately with the run in `pending`/
`running` state instead of blocking on the full agent pipeline, and
what makes task status genuinely incremental (Milestone 11) instead
of all committed at once at the end (how Milestone 6-9 worked).

Milestone 12 adds a `Log` row at every stage transition, so
`GET /workflows/{id}/logs` gives a real activity trail instead of
only the final task tree.
"""

import uuid
from datetime import datetime, timezone

from app.agents.graph.runner import GraphRunner
from app.core.logging import get_logger
from app.db.session import AsyncSessionLocal
from app.models.agent import AgentType
from app.models.log import LogLevel
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.workflow_run import WorkflowStatus
from app.repositories.agent_repository import AgentRepository
from app.repositories.log_repository import LogRepository
from app.repositories.task_repository import TaskRepository
from app.repositories.workflow_run_repository import WorkflowRunRepository
from app.services.n8n_client import N8nClient
from app.services.notification_service import NotificationService

logger = get_logger(__name__)


async def execute_workflow_run(*, workflow_run_id: uuid.UUID, project_id: uuid.UUID, goal: str) -> None:
    async with AsyncSessionLocal() as session:
        runs = WorkflowRunRepository(session)
        tasks = TaskRepository(session)
        agents = AgentRepository(session)
        logs = LogRepository(session)

        async def log(level: LogLevel, message: str, **metadata) -> None:
            await logs.create(workflow_run_id=workflow_run_id, level=level, message=message, metadata=metadata)
            await session.commit()

        run = await runs.get_by_id(workflow_run_id)
        if run is None:
            logger.error("workflow_run_not_found_for_execution", run_id=str(workflow_run_id))
            return

        run.status = WorkflowStatus.RUNNING
        run.started_at = datetime.now(timezone.utc)
        await session.commit()
        await log(LogLevel.INFO, "Run started.")

        root_task = await tasks.create(workflow_run_id=workflow_run_id, title=goal)
        await session.commit()

        runner = GraphRunner()
        final_status = WorkflowStatus.FAILED
        child_task_id_by_title: dict[str, uuid.UUID] = {}
        planner_failed = False

        try:
            async for update in runner.stream(
                workflow_run_id=workflow_run_id, project_id=project_id, goal=goal
            ):
                for node_name, delta in update.items():
                    result = delta.get("result", {})

                    if node_name == "planner":
                        if delta.get("status") == "failed":
                            planner_failed = True
                            await log(LogLevel.ERROR, "Planner failed.", error=delta.get("error"))
                            continue
                        for subtask in result.get("subtasks", []):
                            agent_type = AgentType(subtask["agent_type"])
                            agent = await agents.get_or_create(
                                project_id=project_id, agent_type=agent_type
                            )
                            child = await tasks.create(
                                workflow_run_id=workflow_run_id,
                                title=subtask["title"],
                                agent_id=agent.id,
                                parent_task_id=root_task.id,
                                input={"reasoning": subtask.get("reasoning", "")},
                            )
                            child_task_id_by_title[subtask["title"]] = child.id
                        await session.commit()
                        await log(
                            LogLevel.INFO,
                            f"Planner produced {len(result.get('subtasks', []))} subtask(s).",
                        )

                    elif node_name == "execute_subtasks":
                        for output in result.get("subtask_outputs", []):
                            task_id = child_task_id_by_title.get(output["title"])
                            if task_id is None:
                                continue
                            task = await session.get(Task, task_id)
                            if task is not None:
                                task.status = TaskStatus.COMPLETED
                                task.output = {"content": output["output"]}
                            await log(
                                LogLevel.INFO,
                                f"{output['agent_type']} agent completed: {output['title']}",
                                agent_type=output["agent_type"],
                            )
                        await session.commit()

                    elif node_name == "report":
                        final_report = result.get("final_report")
                        if final_report is not None:
                            root_task.status = TaskStatus.COMPLETED
                            root_task.output = {"content": final_report}
                        final_status = (
                            WorkflowStatus.COMPLETED
                            if delta.get("status") == "completed"
                            else WorkflowStatus.FAILED
                        )
                        await session.commit()
                        await log(
                            LogLevel.INFO if final_status == WorkflowStatus.COMPLETED else LogLevel.ERROR,
                            "Report agent finished." if final_report else "Report agent failed.",
                        )

            if planner_failed:
                final_status = WorkflowStatus.FAILED
        except Exception as exc:
            logger.error("workflow_execution_error", run_id=str(workflow_run_id), error=str(exc))
            await log(LogLevel.ERROR, f"Run crashed: {exc}")
            final_status = WorkflowStatus.FAILED

        run.status = final_status
        run.completed_at = datetime.now(timezone.utc)
        await session.commit()
        await log(
            LogLevel.INFO if final_status == WorkflowStatus.COMPLETED else LogLevel.ERROR,
            f"Run finished with status: {final_status.value}",
        )

        await _notify_run_finished(
            session, project_id=project_id, run_id=workflow_run_id, goal=goal, status=final_status
        )


async def _notify_run_finished(
    session, *, project_id: uuid.UUID, run_id: uuid.UUID, goal: str, status: WorkflowStatus
) -> None:
    """Best-effort: an in-app notification plus an n8n trigger. Never raises."""
    event_type = "workflow_run.completed" if status == WorkflowStatus.COMPLETED else "workflow_run.failed"
    payload = {"run_id": str(run_id), "goal": goal, "status": status.value}

    project = await session.get(Project, project_id)
    if project is not None:
        try:
            await NotificationService(session).notify(
                user_id=project.owner_id, type=event_type, payload=payload
            )
        except Exception:
            pass

    await N8nClient().trigger_workflow(event_type.replace("_", "-").replace(".", "-"), payload)
