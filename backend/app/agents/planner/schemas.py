from pydantic import BaseModel, Field

VALID_AGENT_TYPES = ("research", "marketing", "sales", "finance", "report", "devops")


class SubtaskSpec(BaseModel):
    title: str = Field(description="A short, concrete, actionable description of the subtask.")
    agent_type: str = Field(
        description=f"Which specialist agent should own this subtask. One of: {', '.join(VALID_AGENT_TYPES)}."
    )
    reasoning: str = Field(
        description="One sentence on why this subtask is needed and why this agent owns it."
    )


class PlannerOutput(BaseModel):
    subtasks: list[SubtaskSpec] = Field(
        description="An ordered list of subtasks that together accomplish the goal. "
        "Keep it tight — 2 to 6 subtasks. Do not invent agent types outside the allowed list."
    )
