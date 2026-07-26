import uuid

from fastapi import APIRouter, status

from app.api.v1.deps import CurrentUser, DbSession
from app.repositories.agent_repository import AgentRepository
from app.schemas.agent import AgentRead
from app.schemas.project import ProjectCreate, ProjectRead
from app.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectRead])
async def list_projects(db: DbSession, current_user: CurrentUser) -> list[ProjectRead]:
    service = ProjectService(db)
    return await service.list_for_owner(current_user.id)


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate, db: DbSession, current_user: CurrentUser
) -> ProjectRead:
    service = ProjectService(db)
    return await service.create_project(
        owner_id=current_user.id, name=payload.name, description=payload.description
    )


@router.get("/{project_id}/agents", response_model=list[AgentRead])
async def list_project_agents(
    project_id: uuid.UUID, db: DbSession, current_user: CurrentUser
) -> list[AgentRead]:
    return await AgentRepository(db).list_for_project(project_id)
