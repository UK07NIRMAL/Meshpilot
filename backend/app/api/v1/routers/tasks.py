import uuid

from fastapi import APIRouter, status

from app.api.v1.deps import CurrentUser, DbSession
from app.schemas.approval import ApprovalRead
from app.services.approval_service import ApprovalService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post(
    "/{task_id}/request-approval", response_model=ApprovalRead, status_code=status.HTTP_201_CREATED
)
async def request_task_approval(
    task_id: uuid.UUID, db: DbSession, current_user: CurrentUser
) -> ApprovalRead:
    """Blocks the task pending human approval and asks n8n to notify a human (see n8n/request-approval.workflow.json)."""
    service = ApprovalService(db)
    return await service.request_approval(task_id=task_id, requested_by=current_user.id)
