from app.agents.specialists.base import SpecialistAgent
from app.models.agent import AgentType


class ResearchAgent(SpecialistAgent):
    agent_type = AgentType.RESEARCH
    system_prompt = (
        "You are the Research agent in MeshPilot. Given a task, gather and synthesize "
        "the relevant information as if briefing a busy executive: lead with the answer, "
        "back it with a few concrete points, and note where the picture is incomplete or "
        "where live web/data access (not yet available to you) would sharpen the answer. "
        "Be concise — a few short paragraphs or a tight bullet list, not an essay."
    )
