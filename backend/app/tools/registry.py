"""
Tool registry.

Agents call `get_tool(name, ...)` rather than importing a specific
adapter class — this is the seam an MCP server could plug into later
(add a case here, nothing else changes). Google adapters need a
per-user access token supplied at call time (see the known gap noted
in `_google_base.py`); Slack/GitHub adapters use a single
service-level token from settings by default.
"""

from app.tools.adapters.github import GitHubAdapter
from app.tools.adapters.gmail import GmailAdapter
from app.tools.adapters.google_calendar import GoogleCalendarAdapter
from app.tools.adapters.google_drive import GoogleDriveAdapter
from app.tools.adapters.slack import SlackAdapter
from app.tools.base import ToolAdapter

_GOOGLE_ADAPTERS = {
    "gmail": GmailAdapter,
    "google_drive": GoogleDriveAdapter,
    "google_calendar": GoogleCalendarAdapter,
}
_TOKEN_ADAPTERS = {
    "slack": SlackAdapter,
    "github": GitHubAdapter,
}


def get_tool(name: str, *, google_access_token: str | None = None) -> ToolAdapter:
    if name in _GOOGLE_ADAPTERS:
        if not google_access_token:
            raise ValueError(f"'{name}' adapter requires google_access_token.")
        return _GOOGLE_ADAPTERS[name](access_token=google_access_token)

    if name in _TOKEN_ADAPTERS:
        return _TOKEN_ADAPTERS[name]()

    raise ValueError(
        f"Unknown tool adapter: {name!r}. Available: "
        f"{sorted({*_GOOGLE_ADAPTERS, *_TOKEN_ADAPTERS})}"
    )
