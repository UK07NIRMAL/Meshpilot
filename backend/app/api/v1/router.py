"""
Aggregates every v1 router into a single APIRouter that main.py
mounts under settings.API_V1_PREFIX. New routers (auth, projects,
workflows, agents, ...) get included here as each milestone adds them
— main.py never needs to change.
"""

from fastapi import APIRouter

from app.api.v1.routers import approvals, auth, health, notifications, projects, tasks, webhooks, workflows

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(projects.router)
api_router.include_router(workflows.router)
api_router.include_router(tasks.router)
api_router.include_router(approvals.router)
api_router.include_router(webhooks.router)
api_router.include_router(notifications.router)
