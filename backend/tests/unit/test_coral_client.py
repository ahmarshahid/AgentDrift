"""Unit tests for Coral Protocol MCP client and graceful degradation."""

from unittest.mock import AsyncMock, patch

import pytest

from agentdrift.core.config import Settings
from agentdrift.integrations.coral.client import CoralClient
from agentdrift.integrations.coral.schemas import CoralConnectionState


@pytest.mark.asyncio
async def test_coral_disabled_enters_degraded_mode() -> None:
    """When coral_enabled=False, client uses local fallback without raising."""
    client = CoralClient(settings=Settings(coral_enabled=False))

    thread = await client.create_thread("incident-1", ["swe-planner", "swe-developer"])
    assert thread.thread_id.startswith("local-")
    assert client.state == CoralConnectionState.DEGRADED_COMMUNICATION

    msg = await client.send_message(thread.thread_id, "swe-planner", "Plan ready")
    assert msg.content == "Plan ready"
    assert client.state == CoralConnectionState.DEGRADED_COMMUNICATION

    closed = await client.close_thread(thread.thread_id, "Done")
    assert closed is False


@pytest.mark.asyncio
async def test_coral_unreachable_degrades_gracefully() -> None:
    """When Coral server is unreachable, client logs warning and degrades gracefully."""
    client = CoralClient(settings=Settings(coral_enabled=True, coral_server_url="http://localhost:59999"))

    with patch.object(
        client,
        "_call_mcp_tool",
        new=AsyncMock(side_effect=ConnectionError("Connection refused")),
    ):
        thread = await client.create_thread("incident-2", ["swe-tester"])
        assert thread.thread_id.startswith("fallback-")
        assert client.state == CoralConnectionState.DEGRADED_COMMUNICATION

        msg = await client.send_message(thread.thread_id, "swe-tester", "Tests failed")
        assert msg.sender == "swe-tester"
        assert client.state == CoralConnectionState.DEGRADED_COMMUNICATION
