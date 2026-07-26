import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ValidationError
from app.models.approval import ApprovalStatus
from app.services.approval_service import ApprovalService


class WebhookService:
    """
    Dispatches inbound n8n webhook events by `event_type`. New event
    types get a new `_handle_*` method and an entry in `_handlers` —
    routers/other callers never need to change.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def handle_event(self, event_type: str, payload: dict) -> dict:
        handlers = {
            "approval.decided": self._handle_approval_decided,
        }
        handler = handlers.get(event_type)
        if handler is None:
            return {"status": "ignored", "reason": f"no handler registered for '{event_type}'"}
        return await handler(payload)

    async def _handle_approval_decided(self, payload: dict) -> dict:
        required = {"approval_id", "decision"}
        missing = required - payload.keys()
        if missing:
            raise ValidationError(f"Missing required payload fields: {sorted(missing)}")

        try:
            approval_id = uuid.UUID(payload["approval_id"])
            decision = ApprovalStatus(payload["decision"])
        except ValueError as exc:
            raise ValidationError(f"Invalid approval_id or decision: {exc}") from exc

        decided_by = uuid.UUID(payload["decided_by"]) if payload.get("decided_by") else None

        service = ApprovalService(self.session)
        approval = await service.decide(approval_id=approval_id, decision=decision, decided_by=decided_by)
        return {"approval_id": str(approval.id), "status": approval.status.value}
