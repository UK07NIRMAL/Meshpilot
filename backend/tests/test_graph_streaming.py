import uuid

import pytest

from app.agents.graph.runner import GraphRunner
from app.agents.planner.schemas import PlannerOutput, SubtaskSpec


class _FakeMessage:
    def __init__(self, content: str):
        self.content = content


class _FakeStructuredModel:
    def __init__(self, output: PlannerOutput):
        self._output = output

    async def ainvoke(self, messages):
        return self._output


@pytest.fixture(autouse=True)
def _fake_llm(monkeypatch):
    fake_output = PlannerOutput(
        subtasks=[SubtaskSpec(title="Do the thing", agent_type="research", reasoning="context")]
    )

    def _fake_get_chat_model(**kwargs):
        class _Model:
            def with_structured_output(self, schema):
                return _FakeStructuredModel(fake_output)

            async def ainvoke(self, messages):
                return _FakeMessage("[fake specialist output]")

        return _Model()

    monkeypatch.setattr("app.agents.planner.planner_agent.get_chat_model", _fake_get_chat_model)
    monkeypatch.setattr("app.agents.specialists.base.get_chat_model", _fake_get_chat_model)


@pytest.mark.asyncio
async def test_stream_yields_one_update_per_node_in_order() -> None:
    runner = GraphRunner()
    seen_nodes = []

    async for update in runner.stream(
        workflow_run_id=uuid.uuid4(), project_id=uuid.uuid4(), goal="Ship the thing"
    ):
        seen_nodes.extend(update.keys())

    assert seen_nodes == ["planner", "execute_subtasks", "report"]
