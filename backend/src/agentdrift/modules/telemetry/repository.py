"""Database repository for telemetry, executions, and agent messages."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from agentdrift.modules.telemetry.models import (
    AgentExecution,
    AgentMessage,
    TaskExecution,
    TelemetryEvent,
    ToolExecution,
)


class TelemetryRepository:
    """Persistence boundary for execution records and telemetry events."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_executions(
        self,
        agent_id: uuid.UUID | None = None,
        limit: int = 50,
    ) -> list[AgentExecution]:
        """Return recent agent executions, optionally filtered by agent."""
        stmt = (
            select(AgentExecution)
            .order_by(AgentExecution.started_at.desc())
            .limit(limit)
        )
        if agent_id is not None:
            stmt = stmt.where(AgentExecution.agent_id == agent_id)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_execution(self, execution_id: uuid.UUID) -> AgentExecution | None:
        """Fetch an agent execution by UUID with tasks and events loaded."""
        stmt = (
            select(AgentExecution)
            .where(AgentExecution.id == execution_id)
            .options(
                selectinload(AgentExecution.task_executions),
                selectinload(AgentExecution.telemetry_events),
            )
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def save_execution(self, execution: AgentExecution) -> AgentExecution:
        """Persist a new AgentExecution record."""
        self._session.add(execution)
        await self._session.commit()
        await self._session.refresh(execution)
        return execution

    async def save_task_execution(self, task_exec: TaskExecution) -> TaskExecution:
        """Persist a new TaskExecution record."""
        self._session.add(task_exec)
        await self._session.commit()
        await self._session.refresh(task_exec)
        return task_exec

    async def save_tool_execution(self, tool_exec: ToolExecution) -> ToolExecution:
        """Persist a new ToolExecution record."""
        self._session.add(tool_exec)
        await self._session.commit()
        await self._session.refresh(tool_exec)
        return tool_exec

    async def save_telemetry_events(self, events: list[TelemetryEvent]) -> int:
        """Persist a batch of normalized TelemetryEvent records."""
        if not events:
            return 0
        self._session.add_all(events)
        await self._session.commit()
        return len(events)

    async def save_agent_message(self, message: AgentMessage) -> AgentMessage:
        """Persist an inter-agent communication record."""
        self._session.add(message)
        await self._session.commit()
        await self._session.refresh(message)
        return message
