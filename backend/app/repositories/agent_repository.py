import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.agent import Agent, AgentType


class AgentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_type(self, *, project_id: uuid.UUID, agent_type: AgentType) -> Agent | None:
        result = await self.session.execute(
            select(Agent).where(Agent.project_id == project_id, Agent.type == agent_type)
        )
        return result.scalar_one_or_none()

    async def list_for_project(self, project_id: uuid.UUID) -> list[Agent]:
        result = await self.session.execute(
            select(Agent).where(Agent.project_id == project_id).order_by(Agent.created_at.asc())
        )
        return list(result.scalars().all())

    async def get_or_create(self, *, project_id: uuid.UUID, agent_type: AgentType) -> Agent:
        """
        Every project is expected to have one agent row per AgentType
        (that's what the seed script creates for the demo project),
        but projects created through the API won't have them yet until
        Milestone 8 adds a proper project-provisioning step. Until then,
        auto-provisioning here means the Planner never fails a run just
        because an agent row is missing.
        """
        agent = await self.get_by_type(project_id=project_id, agent_type=agent_type)
        if agent is not None:
            return agent

        agent = Agent(project_id=project_id, name=agent_type.value.title(), type=agent_type, config={})
        self.session.add(agent)
        await self.session.flush()
        return agent
