from fastapi import APIRouter, Header

from app.api.v1.deps import DbSession
from app.config import get_settings
from app.core.exceptions import AuthenticationError
from app.services.webhook_service import WebhookService

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


def _verify_secret(provided: str | None) -> None:
    settings = get_settings()
    if settings.N8N_WEBHOOK_SECRET and provided != settings.N8N_WEBHOOK_SECRET:
        raise AuthenticationError("Invalid or missing webhook secret.")


@router.post("/n8n/{event_type}")
async def n8n_webhook(
    event_type: str,
    payload: dict,
    db: DbSession,
    x_meshpilot_secret: str | None = Header(default=None),
) -> dict:
    """
    Single inbound entrypoint for every n8n callback. `event_type`
    picks the handler (see WebhookService); unrecognized event types
    are acknowledged and ignored rather than rejected, so n8n
    workflows can post new event types before MeshPilot has a handler
    for them without breaking.
    """
    _verify_secret(x_meshpilot_secret)
    service = WebhookService(db)
    result = await service.handle_event(event_type, payload)
    return {"received": True, "event_type": event_type, "result": result}
