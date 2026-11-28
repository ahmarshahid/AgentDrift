"""Unit tests for /api/v1/agents endpoints."""

import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import AsyncClient

from agentdrift.modules.agents.enums import AgentNetwork, AgentStatus
from agentdrift.modules.agents.models import Agent


def _make_agent(name: str = "swe-planner", role: str = "planner") -> Agent:
    now = datetime.now(UTC)
    agent = Agent(
        id=uuid.uuid4(),
        name=name,
        role=role,
        framework="crewai",
        network=AgentNetwork.MONITORED.value,
        status=AgentStatus.HEALTHY.value,
        created_at=now,
        updated_at=now,
    )
    agent.configurations = []
    agent.role_contracts = []
    return agent


@pytest.mark.asyncio
async def test_list_agents(client: AsyncClient, mock_db_session: AsyncMock) -> None:
    """GET /api/v1/agents/ returns registered agents."""
    fake_agent = _make_agent()
    scalars_mock = MagicMock()
    scalars_mock.all.return_value = [fake_agent]
    result_mock = MagicMock()
    result_mock.scalars.return_value = scalars_mock
    mock_db_session.execute.return_value = result_mock

    response = await client.get("/api/v1/agents/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "swe-planner"
    assert data[0]["role"] == "planner"


@pytest.mark.asyncio
async def test_get_agent_not_found(client: AsyncClient, mock_db_session: AsyncMock) -> None:
    """GET /api/v1/agents/{id}/ returns 404 when agent does not exist."""
    result_mock = MagicMock()
    result_mock.scalar_one_or_none.return_value = None
    mock_db_session.execute.return_value = result_mock

    response = await client.get(f"/api/v1/agents/{uuid.uuid4()}/")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_register_agent(client: AsyncClient, mock_db_session: AsyncMock) -> None:
    """POST /api/v1/agents/ registers a new agent with role contract."""
    result_mock = MagicMock()
    result_mock.scalar_one_or_none.return_value = None
    mock_db_session.execute.return_value = result_mock
    mock_db_session.add = MagicMock()
    mock_db_session.commit = AsyncMock()

    async def _fake_refresh(obj: Agent) -> None:
        now = datetime.now(UTC)
        obj.created_at = now
        obj.updated_at = now

    mock_db_session.refresh = AsyncMock(side_effect=_fake_refresh)

    payload = {
        "name": "swe-developer",
        "role": "developer",
        "framework": "crewai",
        "network": "monitored",
        "role_contract": {
            "responsibilities": ["Implement assigned tasks"],
            "approved_tools": ["code_editor"],
            "prohibited_actions": ["Approve own PRs"],
        },
    }
    response = await client.post("/api/v1/agents/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "swe-developer"
    assert data["status"] == "healthy"
