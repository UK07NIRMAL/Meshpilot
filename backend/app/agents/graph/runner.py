"""
GraphRunner is the only place application code invokes the compiled
LangGraph graph. Services call this instead of importing langgraph
directly, so the graph's internals (node structure, checkpointer
backend) can change without touching callers.
"""

import uuid

from app.agents.graph.builder import build_graph
from app.agents.graph.checkpointer import get_checkpointer
from app.agents.graph.state import GraphState


class GraphRunner:
    def __init__(self) -> None:
        self._graph = None

    async def _get_graph(self):
        if self._graph is None:
            checkpointer = await get_checkpointer()
            self._graph = build_graph(checkpointer)
        return self._graph

    async def run(
        self, *, workflow_run_id: uuid.UUID, project_id: uuid.UUID, goal: str
    ) -> GraphState:
        graph = await self._get_graph()
        config = {"configurable": {"thread_id": str(workflow_run_id)}}
        initial_state: GraphState = {
            "workflow_run_id": str(workflow_run_id),
            "project_id": str(project_id),
            "goal": goal,
            "status": "running",
            "messages": [],
        }
        return await graph.ainvoke(initial_state, config=config)

    async def stream(self, *, workflow_run_id: uuid.UUID, project_id: uuid.UUID, goal: str):
        """
        Yields one `{node_name: partial_state}` dict per completed graph
        node (LangGraph's `stream_mode="updates"`), instead of waiting
        for the whole graph to finish like `run()` does. This is what
        lets `app.services.workflow_execution` persist each task's
        status the moment it's known, instead of all at once at the end.
        """
        graph = await self._get_graph()
        config = {"configurable": {"thread_id": str(workflow_run_id)}}
        initial_state: GraphState = {
            "workflow_run_id": str(workflow_run_id),
            "project_id": str(project_id),
            "goal": goal,
            "status": "running",
            "messages": [],
        }
        async for update in graph.astream(initial_state, config=config, stream_mode="updates"):
            yield update
