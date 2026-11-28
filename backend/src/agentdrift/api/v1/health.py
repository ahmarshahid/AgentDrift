"""Health-check endpoints for application, PostgreSQL, and Redis."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from agentdrift.core.logging import get_logger
from agentdrift.db.redis import get_redis_client
from agentdrift.db.session import get_db

logger = get_logger(__name__)

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    """Standard health-check response schema."""

    status: str
    service: str = "agentdrift"


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Return basic application liveness status."""
    return HealthResponse(status="ok")


@router.get("/health/db", response_model=HealthResponse)
async def database_health_check(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> HealthResponse:
    """Verify PostgreSQL connectivity."""
    try:
        await db.execute(text("SELECT 1"))
    except Exception as exc:
        logger.error("database_health_check_failed", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database unavailable",
        ) from exc
    return HealthResponse(status="ok", service="postgres")


@router.get("/health/redis", response_model=HealthResponse)
async def redis_health_check(
    redis: Annotated[Redis, Depends(get_redis_client)],
) -> HealthResponse:
    """Verify Redis connectivity."""
    try:
        pong = await redis.ping()
        if not pong:
            raise RuntimeError("Redis ping returned falsy")
    except Exception as exc:
        logger.error("redis_health_check_failed", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Redis unavailable",
        ) from exc
    return HealthResponse(status="ok", service="redis")
