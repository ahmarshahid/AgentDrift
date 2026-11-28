"""FastAPI application lifespan management."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from agentdrift.core.config import get_settings
from agentdrift.core.logging import configure_logging, get_logger
from agentdrift.db.redis import close_redis_client
from agentdrift.db.session import engine

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize and tear down application resources."""
    settings = get_settings()
    configure_logging(
        log_level=settings.log_level,
        json_logs=settings.app_env == "production",
    )
    logger.info(
        "agentdrift_starting",
        app_env=settings.app_env,
        coral_enabled=settings.coral_enabled,
        otel_enabled=settings.otel_enabled,
    )
    try:
        yield
    finally:
        await close_redis_client()
        await engine.dispose()
        logger.info("agentdrift_stopped")
