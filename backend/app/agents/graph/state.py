"""
Shared LangGraph state schema.

Every node in the graph (Planner, specialists, future nodes) reads
and returns a partial `GraphState`. `messages` uses the `operator.add`
reducer so each node appends to the transcript instead of overwriting
it — LangGraph merges partial node outputs into the running state
using each field's reducer.
"""

import operator
from typing import Annotated, Literal, TypedDict


class GraphState(TypedDict, total=False):
    workflow_run_id: str
    project_id: str
    goal: str
    status: Literal["pending", "running", "completed", "failed"]
    current_task_id: str | None
    messages: Annotated[list[dict], operator.add]
    result: dict | None
    error: str | None
