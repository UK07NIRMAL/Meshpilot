"""
Base class for every specialist agent (Research, Marketing, Sales,
Finance, Report, DevOps).

Deliberately simple for this milestone: a specialist takes a task
title plus some context and returns free-form text via the LLM. Tool
use (actually searching the web, sending a Slack message, etc.) is
Milestone 8's job — `execute()` here is the seam specialists will
call into the tool adapter layer from, without their prompts or
registration needing to change.
"""

from abc import ABC

from app.agents.llm import get_chat_model
from app.models.agent import AgentType


class SpecialistAgent(ABC):
    agent_type: AgentType
    system_prompt: str

    async def execute(self, *, task_title: str, context: dict | None = None) -> str:
        context = context or {}
        model = get_chat_model(temperature=0.4)
        response = await model.ainvoke(
            [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": self._build_user_message(task_title, context)},
            ]
        )
        return response.content

    def _build_user_message(self, task_title: str, context: dict) -> str:
        parts = [f"Task: {task_title}"]
        if context.get("goal"):
            parts.append(f"Overall business goal: {context['goal']}")
        if context.get("reasoning"):
            parts.append(f"Why this task exists: {context['reasoning']}")
        if context.get("subtask_outputs"):
            parts.append(
                f"Outputs from the other agents on this run, to synthesize:\n{context['subtask_outputs']}"
            )
        return "\n\n".join(parts)
