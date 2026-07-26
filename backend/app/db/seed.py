"""
Seed local/dev data.

Run with:
    python -m app.db.seed

Idempotent: re-running it won't create duplicates, it just reports
what already exists.
"""

import asyncio

from app.core.logging import configure_logging, get_logger
from app.core.security import hash_password
from app.db.session import AsyncSessionLocal
from app.models import Agent, AgentType, Project, User, UserRole
from sqlalchemy import select

configure_logging()
logger = get_logger(__name__)

DEMO_ADMIN_EMAIL = "admin@meshpilot.app"
DEMO_ADMIN_PASSWORD = "changeme123"  # local dev only — never used outside seed data
DEMO_PROJECT_NAME = "Demo Workspace"

AGENT_DEFAULTS: list[tuple[str, AgentType]] = [
    ("Planner", AgentType.PLANNER),
    ("Research", AgentType.RESEARCH),
    ("Marketing", AgentType.MARKETING),
    ("Sales", AgentType.SALES),
    ("Finance", AgentType.FINANCE),
    ("Report", AgentType.REPORT),
    ("DevOps", AgentType.DEVOPS),
]


async def seed() -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.email == DEMO_ADMIN_EMAIL)
        )
        admin = result.scalar_one_or_none()

        if admin is None:
            admin = User(
                email=DEMO_ADMIN_EMAIL,
                hashed_password=hash_password(DEMO_ADMIN_PASSWORD),
                full_name="MeshPilot Admin",
                role=UserRole.ADMIN,
            )
            session.add(admin)
            await session.flush()
            logger.info("seed_created_user", email=DEMO_ADMIN_EMAIL)
        else:
            logger.info("seed_user_exists", email=DEMO_ADMIN_EMAIL)

        result = await session.execute(
            select(Project).where(
                Project.owner_id == admin.id, Project.name == DEMO_PROJECT_NAME
            )
        )
        project = result.scalar_one_or_none()

        if project is None:
            project = Project(
                owner_id=admin.id,
                name=DEMO_PROJECT_NAME,
                description="Seeded demo workspace with one of each agent type.",
            )
            session.add(project)
            await session.flush()
            logger.info("seed_created_project", name=DEMO_PROJECT_NAME)
        else:
            logger.info("seed_project_exists", name=DEMO_PROJECT_NAME)

        result = await session.execute(
            select(Agent).where(Agent.project_id == project.id)
        )
        existing_types = {agent.type for agent in result.scalars().all()}

        created = 0
        for name, agent_type in AGENT_DEFAULTS:
            if agent_type in existing_types:
                continue
            session.add(
                Agent(project_id=project.id, name=name, type=agent_type, config={})
            )
            created += 1

        if created:
            logger.info("seed_created_agents", count=created)
        else:
            logger.info("seed_agents_exist")

        await session.commit()

    logger.info(
        "seed_complete",
        admin_email=DEMO_ADMIN_EMAIL,
        admin_password=DEMO_ADMIN_PASSWORD,
        note="Change this password before using anywhere but local dev.",
    )


if __name__ == "__main__":
    asyncio.run(seed())
