import pytest

from app.tools.adapters.github import GitHubAdapter
from app.tools.adapters.slack import SlackAdapter
from app.tools.registry import get_tool


@pytest.mark.asyncio
async def test_slack_adapter_fails_cleanly_without_token() -> None:
    adapter = SlackAdapter(bot_token=None)
    result = await adapter.execute("post_message", {"channel": "#general", "text": "hi"})
    assert result.success is False
    assert "bot token" in result.error


@pytest.mark.asyncio
async def test_slack_adapter_validates_required_params(monkeypatch) -> None:
    adapter = SlackAdapter(bot_token="xoxb-fake")
    result = await adapter.execute("post_message", {"channel": "#general"})  # missing "text"
    assert result.success is False
    assert "Missing required params" in result.error


@pytest.mark.asyncio
async def test_github_adapter_fails_cleanly_without_token() -> None:
    adapter = GitHubAdapter(token=None)
    result = await adapter.execute("create_issue", {"owner": "acme", "repo": "app", "title": "Bug"})
    assert result.success is False
    assert "token" in result.error


@pytest.mark.asyncio
async def test_unsupported_action_returns_helpful_error() -> None:
    adapter = SlackAdapter(bot_token="xoxb-fake")
    result = await adapter.execute("delete_workspace", {})
    assert result.success is False
    assert "does not support action" in result.error


def test_registry_requires_google_access_token() -> None:
    with pytest.raises(ValueError, match="google_access_token"):
        get_tool("gmail")


def test_registry_rejects_unknown_tool() -> None:
    with pytest.raises(ValueError, match="Unknown tool adapter"):
        get_tool("not_a_real_tool")
