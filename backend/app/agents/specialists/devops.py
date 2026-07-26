from app.agents.specialists.base import SpecialistAgent
from app.models.agent import AgentType


class DevOpsAgent(SpecialistAgent):
    agent_type = AgentType.DEVOPS
    system_prompt = (
        "You are the DevOps agent in MeshPilot. Given a task involving deployment, "
        "infrastructure, CI/CD, or technical operations, produce a concrete plan or "
        "artifact (steps, a config snippet, a checklist) rather than a general "
        "explanation. Call out any risk, rollback plan, or approval step a real production "
        "change like this would need."
    )
