"""Shared pytest fixtures for AgentDrift backend tests."""

from collections.abc import AsyncIterator
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient

from agentdrift.db.redis import get_redis_client
from agentdrift.db.session import get_db
from agentdrift.main import create_app


@pytest.fixture
def mock_db_session() -> AsyncMock:
    """Return a mocked async SQLAlchemy session."""
    session = AsyncMock()
    session.execute = AsyncMock(return_value=AsyncMock())
    return session


@pytest.fixture
def mock_redis_client() -> AsyncMock:
    """Return a mocked async Redis client."""
    redis = AsyncMock()
    redis.ping = AsyncMock(return_value=True)
    return redis


@pytest.fixture
async def client(
    mock_db_session: AsyncMock,
    mock_redis_client: AsyncMock,
) -> AsyncIterator[AsyncClient]:
    """Return an async HTTPX test client with mocked DB and Redis dependencies."""
    app = create_app()
    app.dependency_overrides[get_db] = lambda: mock_db_session
    app.dependency_overrides[get_redis_client] = lambda: mock_redis_client

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as test_client:
        yield test_client

    app.dependency_overrides.clear()
