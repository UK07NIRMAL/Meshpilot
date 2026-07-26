import base64
from email.mime.text import MIMEText

from app.tools.adapters._google_base import GoogleAdapterBase
from app.tools.base import ToolAdapter, ToolResult


class GmailAdapter(GoogleAdapterBase, ToolAdapter):
    name = "gmail"
    google_api_service_name = "gmail"
    google_api_version = "v1"

    @property
    def available_actions(self) -> list[str]:
        return ["send_email", "list_messages"]

    async def execute(self, action: str, params: dict) -> ToolResult:
        try:
            if action == "send_email":
                return self._send_email(params)
            if action == "list_messages":
                return self._list_messages(params)
            return self._unsupported_action(action)
        except Exception as exc:
            return ToolResult.fail(f"Gmail API call failed: {exc}")

    def _send_email(self, params: dict) -> ToolResult:
        required = {"to", "subject", "body"}
        missing = required - params.keys()
        if missing:
            return ToolResult.fail(f"Missing required params: {sorted(missing)}")

        message = MIMEText(params["body"])
        message["to"] = params["to"]
        message["subject"] = params["subject"]
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()

        client = self._get_client()
        sent = client.users().messages().send(userId="me", body={"raw": raw}).execute()
        return ToolResult.ok({"message_id": sent.get("id")})

    def _list_messages(self, params: dict) -> ToolResult:
        client = self._get_client()
        response = (
            client.users()
            .messages()
            .list(userId="me", q=params.get("query", ""), maxResults=params.get("max_results", 10))
            .execute()
        )
        return ToolResult.ok({"messages": response.get("messages", [])})
