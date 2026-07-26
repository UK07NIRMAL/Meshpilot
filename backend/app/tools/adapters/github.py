import httpx

from app.config import get_settings
from app.tools.base import ToolAdapter, ToolResult

GITHUB_API_BASE = "https://api.github.com"


class GitHubAdapter(ToolAdapter):
    name = "github"

    def __init__(self, token: str | None = None):
        self._token = token or get_settings().GITHUB_TOKEN

    @property
    def available_actions(self) -> list[str]:
        return ["create_issue", "list_repo_issues"]

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._token}",
            "Accept": "application/vnd.github+json",
        }

    async def execute(self, action: str, params: dict) -> ToolResult:
        if not self._token:
            return ToolResult.fail("GitHub adapter has no token configured (GITHUB_TOKEN).")

        try:
            if action == "create_issue":
                return await self._create_issue(params)
            if action == "list_repo_issues":
                return await self._list_repo_issues(params)
            return self._unsupported_action(action)
        except Exception as exc:
            return ToolResult.fail(f"GitHub API call failed: {exc}")

    async def _create_issue(self, params: dict) -> ToolResult:
        required = {"owner", "repo", "title"}
        missing = required - params.keys()
        if missing:
            return ToolResult.fail(f"Missing required params: {sorted(missing)}")

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{GITHUB_API_BASE}/repos/{params['owner']}/{params['repo']}/issues",
                headers=self._headers(),
                json={"title": params["title"], "body": params.get("body", "")},
            )

        if response.status_code >= 300:
            return ToolResult.fail(f"GitHub error ({response.status_code}): {response.text}")

        issue = response.json()
        return ToolResult.ok({"issue_number": issue.get("number"), "url": issue.get("html_url")})

    async def _list_repo_issues(self, params: dict) -> ToolResult:
        required = {"owner", "repo"}
        missing = required - params.keys()
        if missing:
            return ToolResult.fail(f"Missing required params: {sorted(missing)}")

        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                f"{GITHUB_API_BASE}/repos/{params['owner']}/{params['repo']}/issues",
                headers=self._headers(),
                params={"state": params.get("state", "open"), "per_page": params.get("max_results", 20)},
            )

        if response.status_code >= 300:
            return ToolResult.fail(f"GitHub error ({response.status_code}): {response.text}")

        return ToolResult.ok({"issues": response.json()})
