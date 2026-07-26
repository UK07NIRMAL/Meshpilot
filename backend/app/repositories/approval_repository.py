import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.approval import Approval, ApprovalStatus
from app.models.project import Project
from app.models.task import Task
from app.models.workflow_run import WorkflowRun


class ApprovalRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, approval_id: uuid.UUID) -> Approval | None:
        return await self.session.get(Approval, approval_id)

    async def create(self, *, task_id: uuid.UUID, requested_by: uuid.UUID | None) -> Approval:
        approval = Approval(task_id=task_id, requested_by=requested_by)
        self.session.add(approval)
        await self.session.flush()
        return approval

    async def list_pending_for_owner(self, owner_id: uuid.UUID) -> list[Approval]:
        result = await self.session.execute(
            select(Approval)
            .join(Task, Approval.task_id == Task.id)
            .join(WorkflowRun, Task.workflow_run_id == WorkflowRun.id)
            .join(Project, WorkflowRun.project_id == Project.id)
            .where(Project.owner_id == owner_id, Approval.status == ApprovalStatus.PENDING)
            .order_by(Approval.created_at.asc())
        )
        return list(result.scalars().all())
