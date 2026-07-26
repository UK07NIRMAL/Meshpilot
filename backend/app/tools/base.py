"""
Tool adapter interface.

Every external system (Gmail, Drive, Calendar, Slack, GitHub, and
whatever gets added later) implements this same interface. Agents and
services call `adapter.execute(action, params)` — they never import a
specific adapter's SDK client directly — so adding a new integration,
or later replacing one with an MCP server, means writing one adapter
class and registering it, with zero changes anywhere else.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ToolResult:
    success: bool
    data: dict = field(default_factory=dict)
    error: str | None = None

    @classmethod
    def ok(cls, data: dict | None = None) -> "ToolResult":
        return cls(success=True, data=data or {})

    @classmethod
    def fail(cls, error: str) -> "ToolResult":
        return cls(success=False, error=error)


class ToolAdapter(ABC):
    name: str

    @property
    @abstractmethod
    def available_actions(self) -> list[str]:
        """The action strings this adapter accepts in `execute`."""

    @abstractmethod
    async def execute(self, action: str, params: dict) -> ToolResult:
        """
        Perform `action` with `params`. Implementations should catch
        their own SDK/HTTP exceptions and return `ToolResult.fail(...)`
        rather than raising — callers (agents) treat a failed tool call
        as data to reason about, not a crash.
        """

    def _unsupported_action(self, action: str) -> ToolResult:
        return ToolResult.fail(
            f"{self.name} adapter does not support action '{action}'. "
            f"Supported: {', '.join(self.available_actions)}"
        )
