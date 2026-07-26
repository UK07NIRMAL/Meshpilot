from app.tools.adapters._google_base import GoogleAdapterBase
from app.tools.base import ToolAdapter, ToolResult


class GoogleCalendarAdapter(GoogleAdapterBase, ToolAdapter):
    name = "google_calendar"
    google_api_service_name = "calendar"
    google_api_version = "v3"

    @property
    def available_actions(self) -> list[str]:
        return ["create_event", "list_events"]

    async def execute(self, action: str, params: dict) -> ToolResult:
        try:
            if action == "create_event":
                return self._create_event(params)
            if action == "list_events":
                return self._list_events(params)
            return self._unsupported_action(action)
        except Exception as exc:
            return ToolResult.fail(f"Calendar API call failed: {exc}")

    def _create_event(self, params: dict) -> ToolResult:
        required = {"summary", "start", "end"}
        missing = required - params.keys()
        if missing:
            return ToolResult.fail(f"Missing required params: {sorted(missing)}")

        client = self._get_client()
        event = (
            client.events()
            .insert(
                calendarId=params.get("calendar_id", "primary"),
                body={
                    "summary": params["summary"],
                    "description": params.get("description", ""),
                    "start": {"dateTime": params["start"]},
                    "end": {"dateTime": params["end"]},
                },
            )
            .execute()
        )
        return ToolResult.ok({"event_id": event.get("id"), "html_link": event.get("htmlLink")})

    def _list_events(self, params: dict) -> ToolResult:
        client = self._get_client()
        response = (
            client.events()
            .list(
                calendarId=params.get("calendar_id", "primary"),
                timeMin=params.get("time_min"),
                maxResults=params.get("max_results", 10),
                singleEvents=True,
                orderBy="startTime",
            )
            .execute()
        )
        return ToolResult.ok({"events": response.get("items", [])})
