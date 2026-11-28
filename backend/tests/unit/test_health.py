"""Unit tests for health-check endpoints."""

from unittest.mock import AsyncMock

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_ok(client: AsyncClient) -> None:
    """GET /health returns 200 ok."""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "agentdrift"}


@pytest.mark.asyncio
async def test_health_db_ok(client: AsyncClient) -> None:
    """GET /health/db returns 200 ok when DB query succeeds."""
    response = await client.get("/health/db")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "postgres"}


@pytest.mark.asyncio
async def test_health_db_unavailable(
    client: AsyncClient,
    mock_db_session: AsyncMock,
) -> None:
    """GET /health/db returns 503 when DB raises an error."""
    mock_db_session.execute.side_effect = RuntimeError("connection refused")
    response = await client.get("/health/db")
    assert response.status_code == 503
    assert response.json()["detail"] == "Database unavailable"


@pytest.mark.asyncio
async def test_health_redis_ok(client: AsyncClient) -> None:
    """GET /health/redis returns 200 ok when Redis ping succeeds."""
    response = await client.get("/health/redis")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "redis"}


@pytest.mark.asyncio
async def test_health_redis_unavailable(
    client: AsyncClient,
    mock_redis_client: AsyncMock,
) -> None:
    """GET /health/redis returns 503 when Redis ping fails."""
    mock_redis_client.ping.side_effect = RuntimeError("connection refused")
    response = await client.get("/health/redis")
    assert response.status_code == 503
    assert response.json()["detail"] == "Redis unavailable"
