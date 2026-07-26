import pytest

from app.agents.planner import planner_agent
from app.agents.planner.schemas import PlannerOutput, SubtaskSpec
from app.core.exceptions import AgentExecutionError


class _FakeStructuredModel:
    def __init__(self, output: PlannerOutput):
        self._output = output

    async def ainvoke(self, messages):
        return self._output


class _FakeChatModel:
    def __init__(self, output: PlannerOutput):
        self._output = output

    def with_structured_output(self, schema):
        return _FakeStructuredModel(self._output)


@pytest.mark.asyncio
async def test_decompose_goal_returns_valid_subtasks(monkeypatch) -> None:
    fake_output = PlannerOutput(
        subtasks=[
            SubtaskSpec(title="Research competitor pricing", agent_type="research", reasoning="Need market context."),
            SubtaskSpec(title="Draft pricing page copy", agent_type="marketing", reasoning="Deliverable is a page."),
            SubtaskSpec(title="Summarize for stakeholders", agent_type="report", reasoning="Needs a final summary."),
        ]
    )
    monkeypatch.setattr(planner_agent, "get_chat_model", lambda **kwargs: _FakeChatModel(fake_output))

    result = await planner_agent.decompose_goal("Launch a new pricing page")

    assert len(result.subtasks) == 3
    assert {s.agent_type for s in result.subtasks} <= {
        "research", "marketing", "sales", "finance", "report", "devops",
    }


@pytest.mark.asyncio
async def test_decompose_goal_rejects_invalid_agent_type(monkeypatch) -> None:
    fake_output = PlannerOutput(
        subtasks=[SubtaskSpec(title="Do something", agent_type="not_a_real_agent", reasoning="n/a")]
    )
    monkeypatch.setattr(planner_agent, "get_chat_model", lambda **kwargs: _FakeChatModel(fake_output))

    with pytest.raises(AgentExecutionError):
        await planner_agent.decompose_goal("Some goal")
