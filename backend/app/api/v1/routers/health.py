"""
Health check endpoints for liveness/readiness probes (Docker, k8s,
load balancers, GitHub Actions smoke tests).
"""

from fastapi import APIRouter

from app.config import get_settings
from app.db.redis import ping_redis
from app.db.session import ping_db

router = APIRouter(tags=["health"])


@router.get("/health", summary="Liveness probe")
async def health() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
    }


@router.get("/health/ready", summary="Readiness probe")
async def readiness() -> dict:
    db_ok = await ping_db()
    redis_ok = await ping_redis()
    return {
        "status": "ready" if (db_ok and redis_ok) else "degraded",
        "dependencies": {
            "database": "ok" if db_ok else "unreachable",
            "redis": "ok" if redis_ok else "unreachable",
        },
    }
