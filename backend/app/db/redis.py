"""Async Redis client. One connection pool per process, built from settings."""

from redis.asyncio import Redis

from app.config import get_settings

settings = get_settings()

redis_client: Redis = Redis.from_url(str(settings.REDIS_URL), decode_responses=True)


async def ping_redis() -> bool:
    try:
        return bool(await redis_client.ping())
    except Exception:
        return False
