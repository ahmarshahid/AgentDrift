"""CrewAI BaseEventListener implementation for AgentDrift telemetry."""

import uuid
from collections import deque
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

from crewai.events import BaseEventListener
from crewai.events.event_bus import CrewAIEventsBus
from crewai.events.types.agent_events import (
    AgentExecutionCompletedEvent,
    AgentExecutionErrorEvent,
    AgentExecutionStartedEvent,
)
from crewai.events.types.crew_events import (
    CrewKickoffCompletedEvent,
    CrewKickoffFailedEvent,
    CrewKickoffStartedEvent,
)
from crewai.events.types.llm_events import (
    LLMCallCompletedEvent,
    LLMCallFailedEvent,
    LLMCallStartedEvent,
)
from crewai.events.types.task_events import (
    TaskCompletedEvent,
    TaskFailedEvent,
    TaskStartedEvent,
)
from crewai.events.types.tool_usage_events import (
    ToolExecutionErrorEvent,
    ToolFailureDetectedEvent,
    ToolUsageErrorEvent,
    ToolUsageFinishedEvent,
    ToolUsageStartedEvent,
)

from agentdrift.instrumentation.otel import AgentDriftTracer
from agentdrift.instrumentation.redaction import hash_payload, redact_dict
from agentdrift.modules.telemetry.enums import TelemetrySource
from agentdrift.modules.telemetry.schemas import TelemetryEventCreate

_correlation_id_ctx: ContextVar[uuid.UUID | None] = ContextVar(
    "agentdrift_correlation_id",
    default=None,
)


def set_correlation_id(correlation_id: uuid.UUID) -> None:
    """Bind a correlation ID to the current async/thread execution context."""
    _correlation_id_ctx.set(correlation_id)


def get_correlation_id() -> uuid.UUID:
    """Return the active correlation ID or generate a new one."""
    current = _correlation_id_ctx.get()
    if current is None:
        current = uuid.uuid4()
        _correlation_id_ctx.set(current)
    return current


class AgentDriftEventListener(BaseEventListener):
    """Captures CrewAI lifecycle events, normalizes payloads, and emits OTel spans."""

    def __init__(
        self,
        tracer: AgentDriftTracer | None = None,
        *,
        max_buffer_size: int = 2000,
    ) -> None:
        self._tracer = tracer or AgentDriftTracer()
        self._buffer: deque[TelemetryEventCreate] = deque(maxlen=max_buffer_size)
        super().__init__()

    def setup_listeners(self, crewai_event_bus: CrewAIEventsBus) -> None:
        """Register handlers for Crew, Agent, Task, Tool, and LLM events."""
        event_specs: list[tuple[type[Any], str, str]] = [
            (CrewKickoffStartedEvent, "crew.started", "info"),
            (CrewKickoffCompletedEvent, "crew.completed", "info"),
            (CrewKickoffFailedEvent, "crew.failed", "error"),
            (AgentExecutionStartedEvent, "agent.started", "info"),
            (AgentExecutionCompletedEvent, "agent.completed", "info"),
            (AgentExecutionErrorEvent, "agent.failed", "error"),
            (TaskStartedEvent, "task.started", "info"),
            (TaskCompletedEvent, "task.completed", "info"),
            (TaskFailedEvent, "task.failed", "error"),
            (ToolUsageStartedEvent, "tool.started", "info"),
            (ToolUsageFinishedEvent, "tool.completed", "info"),
            (ToolUsageErrorEvent, "tool.error", "error"),
            (ToolExecutionErrorEvent, "tool.execution_error", "error"),
            (ToolFailureDetectedEvent, "tool.failure_detected", "warning"),
            (LLMCallStartedEvent, "llm.started", "info"),
            (LLMCallCompletedEvent, "llm.completed", "info"),
            (LLMCallFailedEvent, "llm.failed", "error"),
        ]

        for event_cls, event_name, severity in event_specs:
            self._register_handler(crewai_event_bus, event_cls, event_name, severity)

    def _register_handler(
        self,
        bus: CrewAIEventsBus,
        event_cls: type[Any],
        event_name: str,
        severity: str,
    ) -> None:
        @bus.on(event_cls)
        def _handler(source: Any, event: Any) -> None:
            self.record_event(event_name=event_name, source=source, event=event, severity=severity)

    def record_event(
        self,
        *,
        event_name: str,
        source: Any,
        event: Any,
        severity: str = "info",
    ) -> TelemetryEventCreate:
        """Normalize a raw CrewAI event into a redacted TelemetryEventCreate and OTel span."""
        correlation_id = get_correlation_id()
        agent_role = (
            getattr(source, "role", None)
            or getattr(event, "agent_role", None)
            or "unknown"
        )

        raw_payload: dict[str, Any] = {
            "agent_role": str(agent_role),
            "task_name": getattr(event, "task_name", None),
            "tool_name": getattr(event, "tool_name", None),
            "model": getattr(event, "model", None),
            "error": str(getattr(event, "error", "")) or None,
        }

        tool_args = getattr(event, "tool_args", None)
        if tool_args is not None:
            raw_payload["tool_args_hash"] = hash_payload(tool_args)

        clean_payload = redact_dict({k: v for k, v in raw_payload.items() if v is not None})

        with self._tracer.start_agent_span(
            operation=event_name,
            agent_name=str(agent_role),
            correlation_id=str(correlation_id),
            attributes={"agentdrift.severity": severity},
        ) as span:
            trace_id, span_id = self._tracer.get_trace_context(span)

        normalized = TelemetryEventCreate(
            event_type=event_name,
            event_source=TelemetrySource.CREWAI,
            severity=severity,
            otel_trace_id=trace_id,
            otel_span_id=span_id,
            correlation_id=correlation_id,
            timestamp=datetime.now(UTC),
            payload=clean_payload,
        )
        self._buffer.append(normalized)
        return normalized

    def drain_events(self) -> list[TelemetryEventCreate]:
        """Drain and return all buffered normalized telemetry events."""
        events = list(self._buffer)
        self._buffer.clear()
        return events
