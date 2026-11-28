"""Unit tests for /api/v1/executions endpoints."""

import uuid
from datetime import UTC, datetime
from unittest.mock import AsyncMock, MagicMock

import pytest
from httpx import AsyncClient

from agentdrift.modules.telemetry.enums import ExecutionStatus
from agentdrift.modules.telemetry.models import AgentExecution


def _make_execution() -> AgentExecution:
    now = datetime.now(UTC)
    exec_obj = AgentExecution(
        id=uuid.uuid4(),
        agent_id=uuid.uuid4(),
        crew_execution_id=uuid.uuid4(),
        correlation_id=uuid.uuid4(),
        otel_trace_id="a" * 32,
        otel_span_id="b" * 16,
        status=ExecutionStatus.COMPLETED.value,
        started_at=now,
        completed_at=now,
        duration_ms=120,
        prompt_version=1,
        model_id="gpt-4o-mini",
    )
    exec_obj.task_executions = []
    exec_obj.telemetry_events = []
    return exec_obj


@pytest.mark.asyncio
async def test_list_executions(client: AsyncClient, mock_db_session: AsyncMock) -> None:
    """GET /api/v1/executions/ returns execution records."""
    fake_exec = _make_execution()
    scalars_mock = MagicMock()
    scalars_mock.all.return_value = [fake_exec]
    result_mock = MagicMock()
    result_mock.scalars.return_value = scalars_mock
    mock_db_session.execute.return_value = result_mock

    response = await client.get("/api/v1/executions/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["status"] == "completed"


@pytest.mark.asyncio
async def test_get_execution_timeline_not_found(
    client: AsyncClient,
    mock_db_session: AsyncMock,
) -> None:
    """GET /api/v1/executions/{id}/timeline/ returns 404 when missing."""
    result_mock = MagicMock()
    result_mock.scalar_one_or_none.return_value = None
    mock_db_session.execute.return_value = result_mock

    response = await client.get(f"/api/v1/executions/{uuid.uuid4()}/timeline/")
    assert response.status_code == 404
