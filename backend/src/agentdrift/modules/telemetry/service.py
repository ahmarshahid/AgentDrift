"""Application service for querying execution telemetry and timelines."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from agentdrift.core.exceptions import NotFoundError
from agentdrift.modules.telemetry.models import TelemetryEvent
from agentdrift.modules.telemetry.repository import TelemetryRepository
from agentdrift.modules.telemetry.schemas import (
    AgentExecutionResponse,
    ExecutionTimelineResponse,
    TaskExecutionResponse,
    TelemetryEventCreate,
    TelemetryEventResponse,
)


class ExecutionNotFoundError(NotFoundError):
    """Raised when an execution ID cannot be found."""

    def __init__(self, execution_id: str) -> None:
        super().__init__(
            f"Execution '{execution_id}' not found",
            code="execution_not_found",
        )


class TelemetryService:
    """Coordinates telemetry persistence and execution timeline reconstruction."""

    def __init__(self, session: AsyncSession) -> None:
        self._repo = TelemetryRepository(session)

    async def list_executions(
        self,
        agent_id: uuid.UUID | None = None,
        limit: int = 50,
    ) -> list[AgentExecutionResponse]:
        """List recent agent executions."""
        executions = await self._repo.list_executions(agent_id=agent_id, limit=limit)
        return [AgentExecutionResponse.model_validate(e) for e in executions]

    async def get_execution(self, execution_id: uuid.UUID) -> AgentExecutionResponse:
        """Return a single execution summary."""
        execution = await self._repo.get_execution(execution_id)
        if execution is None:
            raise ExecutionNotFoundError(str(execution_id))
        return AgentExecutionResponse.model_validate(execution)

    async def get_execution_timeline(
        self,
        execution_id: uuid.UUID,
    ) -> ExecutionTimelineResponse:
        """Return chronological tasks and telemetry events for an execution."""
        execution = await self._repo.get_execution(execution_id)
        if execution is None:
            raise ExecutionNotFoundError(str(execution_id))

        sorted_tasks = sorted(execution.task_executions, key=lambda t: t.started_at)
        sorted_events = sorted(execution.telemetry_events, key=lambda ev: ev.timestamp)

        return ExecutionTimelineResponse(
            execution=AgentExecutionResponse.model_validate(execution),
            tasks=[TaskExecutionResponse.model_validate(t) for t in sorted_tasks],
            events=[TelemetryEventResponse.model_validate(ev) for ev in sorted_events],
        )

    async def record_events(self, events: list[TelemetryEventCreate]) -> int:
        """Persist normalized telemetry events."""
        records = [
            TelemetryEvent(
                agent_id=ev.agent_id,
                agent_execution_id=ev.agent_execution_id,
                event_type=ev.event_type,
                event_source=ev.event_source.value,
                severity=ev.severity,
                otel_trace_id=ev.otel_trace_id,
                otel_span_id=ev.otel_span_id,
                correlation_id=ev.correlation_id,
                timestamp=ev.timestamp,
                payload=ev.payload,
            )
            for ev in events
        ]
        return await self._repo.save_telemetry_events(records)
