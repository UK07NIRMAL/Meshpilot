from app.tools.adapters._google_base import GoogleAdapterBase
from app.tools.base import ToolAdapter, ToolResult


class GoogleDriveAdapter(GoogleAdapterBase, ToolAdapter):
    name = "google_drive"
    google_api_service_name = "drive"
    google_api_version = "v3"

    @property
    def available_actions(self) -> list[str]:
        return ["list_files", "get_file_metadata"]

    async def execute(self, action: str, params: dict) -> ToolResult:
        try:
            if action == "list_files":
                return self._list_files(params)
            if action == "get_file_metadata":
                return self._get_file_metadata(params)
            return self._unsupported_action(action)
        except Exception as exc:
            return ToolResult.fail(f"Drive API call failed: {exc}")

    def _list_files(self, params: dict) -> ToolResult:
        client = self._get_client()
        response = (
            client.files()
            .list(
                q=params.get("query"),
                pageSize=params.get("max_results", 10),
                fields="files(id, name, mimeType, modifiedTime, webViewLink)",
            )
            .execute()
        )
        return ToolResult.ok({"files": response.get("files", [])})

    def _get_file_metadata(self, params: dict) -> ToolResult:
        if "file_id" not in params:
            return ToolResult.fail("Missing required param: file_id")

        client = self._get_client()
        file = (
            client.files()
            .get(fileId=params["file_id"], fields="id, name, mimeType, modifiedTime, webViewLink")
            .execute()
        )
        return ToolResult.ok({"file": file})
