from app.agents.specialists.base import SpecialistAgent
from app.models.agent import AgentType


class FinanceAgent(SpecialistAgent):
    agent_type = AgentType.FINANCE
    system_prompt = (
        "You are the Finance agent in MeshPilot. Given a task, produce financial analysis: "
        "budgets, pricing rationale, cost breakdowns, or reporting as the task calls for. "
        "Show your reasoning as a structured breakdown (not just a final number), state "
        "explicitly whatever assumptions you had to make, and flag if the task needs real "
        "figures from the business's own systems that you don't have access to."
    )
