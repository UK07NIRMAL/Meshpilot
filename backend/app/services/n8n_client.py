"""
n8n client — the outbound half of the LangGraph/n8n boundary.

MeshPilot triggers n8n workflows for anything that's really
*execution* rather than *reasoning*: sending a notification, kicking
off a scheduled retry, posting to an external channel to request a
human approval. n8n owns scheduling/retry/webhook mechanics; MeshPilot
just fires a webhook and moves on.

Every call here is best-effort: if n8n isn't configured or is
unreachable, `trigger_workflow` returns False instead of raising.
A workflow run completing successfully must never fail because the
notification side-channel is down.
"""

import httpx

from app.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class N8nClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.N8N_BASE_URL
        self.webhook_secret = settings.N8N_WEBHOOK_SECRET

    async def trigger_workflow(self, webhook_path: str, payload: dict) -> bool:
        if not self.base_url:
            logger.debug("n8n_not_configured", webhook_path=webhook_path)
            return False

        url = f"{self.base_url.rstrip('/')}/webhook/{webhook_path.lstrip('/')}"
        headers = {"X-MeshPilot-Secret": self.webhook_secret} if self.webhook_secret else {}

        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(url, json=payload, headers=headers)
            ok = response.status_code < 300
            if not ok:
                logger.warning("n8n_trigger_failed", webhook_path=webhook_path, status_code=response.status_code)
            return ok
        except Exception as exc:
            logger.warning("n8n_trigger_error", webhook_path=webhook_path, error=str(exc))
            return False
