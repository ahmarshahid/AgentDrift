"""Pydantic schemas for the telemetry and execution API."""

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from agentdrift.modules.telemetry.enums import (
    ExecutionStatus,
    TaskStatus,
    TelemetrySource,
    ToolStatus,
)


class TelemetryEventCreate(BaseModel):
    """Normalized telemetry event ready for persistence."""

    agent_id: uuid.UUID | None = None
    agent_execution_id: uuid.UUID | None = None
    event_type: str = Field(min_length=1, max_length=128)
    event_source: TelemetrySource
    severity: str = Field(default="info", max_length=16)
    otel_trace_id: str | None = None
    otel_span_id: str | None = None
    correlation_id: uuid.UUID
    timestamp: datetime
    payload: dict[str, Any] = Field(default_factory=dict)


class TelemetryEventResponse(BaseModel):
    """Serialized telemetry event."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    agent_id: uuid.UUID | None
    agent_execution_id: uuid.UUID | None
    event_type: str
    event_source: str
    severity: str
    otel_trace_id: str | None
    otel_span_id: str | None
    correlation_id: uuid.UUID
    timestamp: datetime
    payload: dict[str, Any]


class ToolExecutionResponse(BaseModel):
    """Serialized tool execution record."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    task_execution_id: uuid.UUID | None
    agent_execution_id: uuid.UUID
    tool_name: str
    tool_version: str | None
    status: ToolStatus
    started_at: datetime
    completed_at: datetime | None
    duration_ms: int | None
    input_hash: str | None
    result_summary: str | None
    error_message: str | None
    retry_count: int


class TaskExecutionResponse(BaseModel):
    """Serialized task execution record."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    agent_execution_id: uuid.UUID
    agent_id: uuid.UUID
    task_name: str
    status: TaskStatus
    started_at: datetime
    completed_at: datetime | None
    duration_ms: int | None
    output_summary: str | None
    quality_score: float | None
    token_count: int | None


class AgentExecutionResponse(BaseModel):
    """Serialized agent execution summary."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    agent_id: uuid.UUID
    crew_execution_id: uuid.UUID | None
    correlation_id: uuid.UUID
    otel_trace_id: str | None
    otel_span_id: str | None
    status: ExecutionStatus
    started_at: datetime
    completed_at: datetime | None
    duration_ms: int | None
    prompt_version: int | None
    model_id: str | None
    input_token_count: int | None
    output_token_count: int | None
    error_type: str | None
    error_message: str | None


class ExecutionTimelineResponse(BaseModel):
    """Chronological timeline of events and tasks for an execution."""

    execution: AgentExecutionResponse
    tasks: list[TaskExecutionResponse]
    events: list[TelemetryEventResponse]
