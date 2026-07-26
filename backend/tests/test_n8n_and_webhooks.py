import pytest

from app.services.n8n_client import N8nClient


@pytest.mark.asyncio
async def test_n8n_trigger_returns_false_when_unconfigured(monkeypatch) -> None:
    from app.config import get_settings

    get_settings.cache_clear()
    client = N8nClient()
    client.base_url = None  # simulate N8N_BASE_URL unset regardless of environment

    result = await client.trigger_workflow("workflow-run-completed", {"run_id": "abc"})
    assert result is False


@pytest.mark.asyncio
async def test_webhook_service_ignores_unknown_event_type() -> None:
    from app.services.webhook_service import WebhookService

    # No DB session needed for an unknown event type — it's ignored before any lookup.
    service = WebhookService(session=None)
    result = await service.handle_event("some.unknown.event", {})
    assert result["status"] == "ignored"


@pytest.mark.asyncio
async def test_webhook_service_validates_approval_payload() -> None:
    from app.core.exceptions import ValidationError
    from app.services.webhook_service import WebhookService

    service = WebhookService(session=None)
    with pytest.raises(ValidationError):
        await service.handle_event("approval.decided", {"decision": "approved"})  # missing approval_id
