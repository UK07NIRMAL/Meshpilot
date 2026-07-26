import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.models.agent import AgentType
from app.models.project import Project
from app.repositories.agent_repository import AgentRepository
from app.repositories.project_repository import ProjectRepository


class ProjectService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.projects = ProjectRepository(session)
        self.agents = AgentRepository(session)

    async def create_project(
        self, *, owner_id: uuid.UUID, name: str, description: str | None
    ) -> Project:
        project = await self.projects.create(owner_id=owner_id, name=name, description=description)

        # Every project gets the full agent roster up front — same
        # convention as app/db/seed.py — so a first-time user can
        # launch a goal immediately instead of hitting the auto-
        # provisioning fallback in AgentRepository.get_or_create.
        for agent_type in AgentType:
            await self.agents.get_or_create(project_id=project.id, agent_type=agent_type)

        await self.session.commit()
        await self.session.refresh(project)
        return project

    async def list_for_owner(self, owner_id: uuid.UUID) -> list[Project]:
        return await self.projects.list_for_owner(owner_id)

    async def get_project(self, project_id: uuid.UUID) -> Project:
        project = await self.projects.get_by_id(project_id)
        if project is None:
            raise NotFoundError("Project not found.")
        return project
