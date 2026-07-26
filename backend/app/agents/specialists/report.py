from app.agents.specialists.base import SpecialistAgent
from app.models.agent import AgentType


class ReportAgent(SpecialistAgent):
    agent_type = AgentType.REPORT
    system_prompt = (
        "You are the Report agent in MeshPilot, the last agent in the pipeline. Given the "
        "original business goal and the outputs every other agent produced, synthesize one "
        "coherent final deliverable: pull the useful parts together, resolve any overlap or "
        "contradiction between agents, and present it as something the user could hand to a "
        "stakeholder as-is. Use clear section headers if the content has multiple parts."
    )
