import httpx

from app.config import get_settings
from app.tools.base import ToolAdapter, ToolResult

SLACK_API_BASE = "https://slack.com/api"


class SlackAdapter(ToolAdapter):
    name = "slack"

    def __init__(self, bot_token: str | None = None):
        self._bot_token = bot_token or get_settings().SLACK_BOT_TOKEN

    @property
    def available_actions(self) -> list[str]:
        return ["post_message", "list_channels"]

    async def execute(self, action: str, params: dict) -> ToolResult:
        if not self._bot_token:
            return ToolResult.fail("Slack adapter has no bot token configured (SLACK_BOT_TOKEN).")

        try:
            if action == "post_message":
                return await self._post_message(params)
            if action == "list_channels":
                return await self._list_channels(params)
            return self._unsupported_action(action)
        except Exception as exc:
            return ToolResult.fail(f"Slack API call failed: {exc}")

    async def _post_message(self, params: dict) -> ToolResult:
        required = {"channel", "text"}
        missing = required - params.keys()
        if missing:
            return ToolResult.fail(f"Missing required params: {sorted(missing)}")

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{SLACK_API_BASE}/chat.postMessage",
                headers={"Authorization": f"Bearer {self._bot_token}"},
                json={"channel": params["channel"], "text": params["text"]},
            )
            body = response.json()

        if not body.get("ok"):
            return ToolResult.fail(f"Slack error: {body.get('error', 'unknown_error')}")
        return ToolResult.ok({"ts": body.get("ts"), "channel": body.get("channel")})

    async def _list_channels(self, params: dict) -> ToolResult:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{SLACK_API_BASE}/conversations.list",
                headers={"Authorization": f"Bearer {self._bot_token}"},
                params={"limit": params.get("max_results", 20)},
            )
            body = response.json()

        if not body.get("ok"):
            return ToolResult.fail(f"Slack error: {body.get('error', 'unknown_error')}")
        return ToolResult.ok({"channels": body.get("channels", [])})
