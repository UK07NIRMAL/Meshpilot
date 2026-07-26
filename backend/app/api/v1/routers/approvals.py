import uuid

from fastapi import APIRouter

from app.api.v1.deps import CurrentUser, DbSession
from app.schemas.approval import ApprovalDecisionRequest, ApprovalRead
from app.services.approval_service import ApprovalService

router = APIRouter(prefix="/approvals", tags=["approvals"])


@router.get("", response_model=list[ApprovalRead])
async def list_pending_approvals(db: DbSession, current_user: CurrentUser) -> list[ApprovalRead]:
    """Pending approvals across every project the current user owns."""
    service = ApprovalService(db)
    return await service.list_pending_for_owner(current_user.id)


@router.post("/{approval_id}/decide", response_model=ApprovalRead)
async def decide_approval(
    approval_id: uuid.UUID, payload: ApprovalDecisionRequest, db: DbSession, current_user: CurrentUser
) -> ApprovalRead:
    """Decides an approval directly from the app, as an alternative to the n8n/Slack round-trip."""
    service = ApprovalService(db)
    return await service.decide(
        approval_id=approval_id, decision=payload.decision, decided_by=current_user.id
    )
