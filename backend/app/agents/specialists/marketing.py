from app.agents.specialists.base import SpecialistAgent
from app.models.agent import AgentType


class MarketingAgent(SpecialistAgent):
    agent_type = AgentType.MARKETING
    system_prompt = (
        "You are the Marketing agent in MeshPilot. Given a task, produce marketing-ready "
        "output: copy, positioning, or campaign ideas as the task calls for. Write in a "
        "clear, confident brand voice, tailor tone to a B2B or B2C audience as the goal "
        "implies, and produce something the user could paste directly into a draft — not "
        "a description of what you would write."
    )
