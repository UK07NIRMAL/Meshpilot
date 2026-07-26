"""
The Planner agent: turns a plain-language business goal into an
ordered list of subtasks, each owned by one specialist agent type.

Deliberately does not touch the database. It's a pure function of
(goal) -> PlannerOutput, called from the LangGraph node in
`app.agents.graph.builder`. Persisting the resulting task tree is the
graph runner/service's job (see `app.services.task_service`) — keeping
the agent itself DB-free means it stays trivially unit-testable and
its output stays JSON-serializable for LangGraph checkpointing.
"""

from app.agents.llm import get_chat_model
from app.agents.planner.prompts import PLANNER_SYSTEM_PROMPT
from app.agents.planner.schemas import VALID_AGENT_TYPES, PlannerOutput
from app.core.exceptions import AgentExecutionError


async def decompose_goal(goal: str) -> PlannerOutput:
    model = get_chat_model(temperature=0.2)
    structured_model = model.with_structured_output(PlannerOutput)

    try:
        output: PlannerOutput = await structured_model.ainvoke(
            [
                {"role": "system", "content": PLANNER_SYSTEM_PROMPT},
                {"role": "user", "content": f"Business goal:\n{goal}"},
            ]
        )
    except Exception as exc:
        raise AgentExecutionError(f"Planner failed to decompose goal: {exc}") from exc

    if not output.subtasks:
        raise AgentExecutionError("Planner returned zero subtasks for a non-empty goal.")

    invalid = [s for s in output.subtasks if s.agent_type not in VALID_AGENT_TYPES]
    if invalid:
        raise AgentExecutionError(
            f"Planner assigned unknown agent type(s): {[s.agent_type for s in invalid]}"
        )

    return output
