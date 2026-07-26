import uuid

import pytest

from app.agents.graph import builder
from app.agents.planner.schemas import PlannerOutput, SubtaskSpec
from app.agents.graph.runner import GraphRunner


class _FakeMessage:
    def __init__(self, content: str):
        self.content = content


class _FakePlainModel:
    """Fakes the plain (non-structured-output) chat model specialists call."""

    async def ainvoke(self, messages):
        system = messages[0]["content"]
        return _FakeMessage(f"[fake output for: {system[:20]}...]")


class _FakeStructuredModel:
    def __init__(self, output: PlannerOutput):
        self._output = output

    async def ainvoke(self, messages):
        return self._output


@pytest.fixture(autouse=True)
def _fake_llm(monkeypatch):
    fake_planner_output = PlannerOutput(
        subtasks=[
            SubtaskSpec(title="Research the market", agent_type="research", reasoning="context"),
            SubtaskSpec(title="Write the summary", agent_type="report", reasoning="deliverable"),
        ]
    )

    def _fake_get_chat_model(**kwargs):
        class _Model:
            def with_structured_output(self, schema):
                return _FakeStructuredModel(fake_planner_output)

            async def ainvoke(self, messages):
                return await _FakePlainModel().ainvoke(messages)

        return _Model()

    monkeypatch.setattr("app.agents.planner.planner_agent.get_chat_model", _fake_get_chat_model)
    monkeypatch.setattr("app.agents.specialists.base.get_chat_model", _fake_get_chat_model)


@pytest.mark.asyncio
async def test_full_graph_produces_a_final_report() -> None:
    runner = GraphRunner()
    result = await runner.run(
        workflow_run_id=uuid.uuid4(),
        project_id=uuid.uuid4(),
        goal="Launch a referral program",
    )

    assert result["status"] == "completed"
    assert result["result"]["final_report"] is not None
    assert len(result["result"]["subtask_outputs"]) == 2
