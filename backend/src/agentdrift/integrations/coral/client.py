"""Coral Protocol MCP client with graceful degradation."""

import uuid
from typing import Any

from mcp import ClientSession
from mcp.client.sse import sse_client

from agentdrift.core.config import Settings, get_settings
from agentdrift.core.logging import get_logger
from agentdrift.integrations.coral.schemas import (
    CoralConnectionState,
    CoralMessage,
    CoralThread,
)

logger = get_logger(__name__)


class CoralClient:
    """Async client for Coral Protocol MCP tools with fallback behavior.

    When Coral is disabled or unreachable, operations transition the client into
    DEGRADED_COMMUNICATION state and return local fallback records so that
    monitored agents and statistical detection remain operational.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self.state: CoralConnectionState = (
            CoralConnectionState.DISCONNECTED
            if self._settings.coral_enabled
            else CoralConnectionState.DEGRADED_COMMUNICATION
        )

    async def _call_mcp_tool(self, tool_name: str, arguments: dict[str, Any]) -> Any:
        """Invoke a Coral MCP tool over SSE transport."""
        sse_url = f"{self._settings.coral_server_url.rstrip('/')}/sse"
        async with (
            sse_client(sse_url) as (read_stream, write_stream),
            ClientSession(read_stream, write_stream) as session,
        ):
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)
            self.state = CoralConnectionState.CONNECTED
            return result

    async def create_thread(
        self,
        name: str,
        participants: list[str],
    ) -> CoralThread:
        """Create a Coral communication thread, falling back cleanly if unavailable."""
        if not self._settings.coral_enabled:
            self.state = CoralConnectionState.DEGRADED_COMMUNICATION
            return CoralThread(
                thread_id=f"local-{uuid.uuid4().hex[:12]}",
                name=name,
                participants=participants,
            )

        try:
            result = await self._call_mcp_tool(
                "coral_create_thread",
                {"threadName": name, "participantIds": participants},
            )
            thread_id = getattr(result, "thread_id", None) or f"coral-{uuid.uuid4().hex[:12]}"
            return CoralThread(
                thread_id=str(thread_id),
                name=name,
                participants=participants,
            )
        except Exception as exc:
            self.state = CoralConnectionState.DEGRADED_COMMUNICATION
            logger.warning(
                "coral_create_thread_degraded",
                thread_name=name,
                error=str(exc),
            )
            return CoralThread(
                thread_id=f"fallback-{uuid.uuid4().hex[:12]}",
                name=name,
                participants=participants,
            )

    async def send_message(
        self,
        thread_id: str,
        sender: str,
        content: str,
        mentions: list[str] | None = None,
    ) -> CoralMessage:
        """Send a message to a Coral thread with degraded-mode fallback."""
        mention_list = mentions or []
        message = CoralMessage(
            thread_id=thread_id,
            sender=sender,
            content=content,
            mentions=mention_list,
        )

        if not self._settings.coral_enabled:
            self.state = CoralConnectionState.DEGRADED_COMMUNICATION
            return message

        try:
            await self._call_mcp_tool(
                "coral_send_message",
                {
                    "threadId": thread_id,
                    "content": content,
                    "mentions": mention_list,
                },
            )
        except Exception as exc:
            self.state = CoralConnectionState.DEGRADED_COMMUNICATION
            logger.warning(
                "coral_send_message_degraded",
                thread_id=thread_id,
                sender=sender,
                error=str(exc),
            )
        return message

    async def close_thread(self, thread_id: str, summary: str) -> bool:
        """Close a Coral thread; returns True if closed remotely, False if degraded."""
        if not self._settings.coral_enabled:
            self.state = CoralConnectionState.DEGRADED_COMMUNICATION
            return False

        try:
            await self._call_mcp_tool(
                "coral_close_thread",
                {"threadId": thread_id, "summary": summary},
            )
            return True
        except Exception as exc:
            self.state = CoralConnectionState.DEGRADED_COMMUNICATION
            logger.warning(
                "coral_close_thread_degraded",
                thread_id=thread_id,
                error=str(exc),
            )
            return False
