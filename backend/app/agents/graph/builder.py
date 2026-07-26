"""
Compiles the MeshPilot LangGraph.

Flow: planner -> execute_subtasks -> report -> END, short-circuiting
to END if the planner fails. `execute_subtasks` loops over the
Planner's subtask list and calls each one's specialist agent
in-process (Milestone 7); `report` asks the Report agent to
synthesize everything into one final deliverable.

Graph state stays JSON-serializable throughout (plain dicts/strings,
no ORM objects) so LangGraph can checkpoint it — persisting the
result as real Task rows happens after the graph finishes, in
`app.services.task_service`.
"""

from langgraph.graph import END, START, StateGraph

from app.agents.graph.state import GraphState
from app.agents.planner.planner_agent import decompose_goal
from app.agents.specialists.registry import get_specialist
from app.core.exceptions import AgentExecutionError


async def _planner_node(state: GraphState) -> dict:
    try:
        planner_output = await decompose_goal(state["goal"])
    except AgentExecutionError as exc:
        return {
            "status": "failed",
            "error": str(exc),
            "messages": [{"role": "system", "content": f"Planner failed: {exc}"}],
        }

    subtasks = [s.model_dump() for s in planner_output.subtasks]
    return {
        "status": "running",
        "messages": [
            {"role": "planner", "content": f"Decomposed goal into {len(subtasks)} subtask(s)."}
        ],
        "result": {"subtasks": subtasks},
    }


async def _execute_subtasks_node(state: GraphState) -> dict:
    subtasks = state.get("result", {}).get("subtasks", [])
    outputs: list[dict] = []
    messages: list[dict] = []

    for subtask in subtasks:
        agent_type = subtask["agent_type"]
        try:
            specialist = get_specialist(agent_type)
            output_text = await specialist.execute(
                task_title=subtask["title"],
                context={"goal": state["goal"], "reasoning": subtask.get("reasoning", "")},
            )
        except Exception as exc:
            output_text = f"[{agent_type} agent failed: {exc}]"

        outputs.append({"title": subtask["title"], "agent_type": agent_type, "output": output_text})
        messages.append({"role": agent_type, "content": output_text})

    result = dict(state.get("result", {}))
    result["subtask_outputs"] = outputs
    return {"messages": messages, "result": result}


async def _report_node(state: GraphState) -> dict:
    subtask_outputs = state.get("result", {}).get("subtask_outputs", [])
    synthesis_input = "\n\n".join(
        f"[{o['agent_type']}] {o['title']}:\n{o['output']}" for o in subtask_outputs
    )

    try:
        report_specialist = get_specialist("report")
        final_report = await report_specialist.execute(
            task_title=f"Synthesize a final report for the goal: {state['goal']}",
            context={"subtask_outputs": synthesis_input},
        )
        status = "completed"
        message = {"role": "report", "content": "Final report generated."}
    except Exception as exc:
        final_report = None
        status = "failed"
        message = {"role": "system", "content": f"Report agent failed: {exc}"}

    result = dict(state.get("result", {}))
    result["final_report"] = final_report
    return {"status": status, "messages": [message], "result": result}


def _route_after_planner(state: GraphState) -> str:
    return END if state.get("status") == "failed" else "execute_subtasks"


def build_graph(checkpointer):
    graph = StateGraph(GraphState)
    graph.add_node("planner", _planner_node)
    graph.add_node("execute_subtasks", _execute_subtasks_node)
    graph.add_node("report", _report_node)

    graph.add_edge(START, "planner")
    graph.add_conditional_edges(
        "planner", _route_after_planner, {"execute_subtasks": "execute_subtasks", END: END}
    )
    graph.add_edge("execute_subtasks", "report")
    graph.add_edge("report", END)

    return graph.compile(checkpointer=checkpointer)
