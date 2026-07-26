import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ValidationError
from app.models.agent import AgentType
from app.models.task import Task, TaskStatus
from app.repositories.agent_repository import AgentRepository
from app.repositories.task_repository import TaskRepository


class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.tasks = TaskRepository(session)
        self.agents = AgentRepository(session)

    async def persist_planner_output(
        self,
        *,
        workflow_run_id: uuid.UUID,
        project_id: uuid.UUID,
        goal: str,
        subtasks: list[dict],
        subtask_outputs: list[dict] | None = None,
        final_report: str | None = None,
    ) -> Task:
        """
        Creates the root task (the goal itself) and one child task per
        Planner subtask, each assigned to its specialist agent. If the
        graph already executed the subtasks (Milestone 7+), their
        outputs and the final report are attached in the same pass so
        the DB reflects a completed run, not just a plan.
        """
        root_task = await self.tasks.create(workflow_run_id=workflow_run_id, title=goal)

        outputs_by_title = {o["title"]: o["output"] for o in (subtask_outputs or [])}

        for subtask in subtasks:
            try:
                agent_type = AgentType(subtask["agent_type"])
            except ValueError as exc:
                raise ValidationError(f"Unknown agent_type from planner: {subtask['agent_type']}") from exc

            agent = await self.agents.get_or_create(project_id=project_id, agent_type=agent_type)
            task = await self.tasks.create(
                workflow_run_id=workflow_run_id,
                title=subtask["title"],
                agent_id=agent.id,
                parent_task_id=root_task.id,
                input={"reasoning": subtask.get("reasoning", "")},
            )

            output_text = outputs_by_title.get(subtask["title"])
            if output_text is not None:
                task.status = TaskStatus.COMPLETED
                task.output = {"content": output_text}

        if final_report is not None:
            root_task.status = TaskStatus.COMPLETED
            root_task.output = {"content": final_report}

        await self.session.commit()
        await self.session.refresh(root_task)
        return root_task
