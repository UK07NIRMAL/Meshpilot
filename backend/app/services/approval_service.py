import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.approval import Approval, ApprovalStatus
from app.models.task import Task, TaskStatus
from app.repositories.approval_repository import ApprovalRepository
from app.services.n8n_client import N8nClient


class ApprovalService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.approvals = ApprovalRepository(session)
        self._n8n = N8nClient()

    async def request_approval(
        self, *, task_id: uuid.UUID, requested_by: uuid.UUID | None
    ) -> Approval:
        approval = await self.approvals.create(task_id=task_id, requested_by=requested_by)
        task = await self.session.get(Task, task_id)
        if task is not None:
            task.status = TaskStatus.BLOCKED
        await self.session.commit()
        await self.session.refresh(approval)

        # Best-effort: hands off to n8n to actually ask a human (Slack, email, ...).
        # See n8n/request-approval.workflow.json for an example n8n-side workflow.
        await self._n8n.trigger_workflow(
            "request-approval",
            {"approval_id": str(approval.id), "task_id": str(task_id)},
        )
        return approval

    async def decide(
        self, *, approval_id: uuid.UUID, decision: ApprovalStatus, decided_by: uuid.UUID | None = None
    ) -> Approval:
        """
        Resolves a pending approval. Called either by the n8n inbound
        webhook (a human clicked approve/reject in Slack) or directly
        from the in-app Approvals page (Milestone 12) — either way,
        this is the one place a blocked task gets unblocked.
        """
        approval = await self.approvals.get_by_id(approval_id)
        if approval is None:
            raise NotFoundError("Approval not found.")

        approval.status = decision
        approval.decided_by = decided_by
        approval.decided_at = datetime.now(timezone.utc)

        task = await self.session.get(Task, approval.task_id)
        if task is not None:
            task.status = (
                TaskStatus.PENDING if decision == ApprovalStatus.APPROVED else TaskStatus.FAILED
            )

        await self.session.commit()
        await self.session.refresh(approval)
        return approval

    async def list_pending_for_owner(self, owner_id: uuid.UUID) -> list[Approval]:
        return await self.approvals.list_pending_for_owner(owner_id)
