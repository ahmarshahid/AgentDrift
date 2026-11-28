"""SQLAlchemy 2 persistence models for telemetry, executions, and agent messages."""

import uuid
from datetime import UTC, datetime
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from agentdrift.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from agentdrift.modules.telemetry.enums import ExecutionStatus, TaskStatus, ToolStatus


class AgentExecution(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Execution record for a single agent run within a crew or workflow."""

    __tablename__ = "agent_executions"
    __table_args__ = (
        Index("ix_agent_executions_agent_started", "agent_id", "started_at"),
        Index("ix_agent_executions_correlation", "correlation_id"),
    )

    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    crew_execution_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    correlation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    otel_trace_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    otel_span_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=ExecutionStatus.STARTED.value,
        index=True,
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    prompt_version: Mapped[int | None] = mapped_column(Integer, nullable=True)
    model_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    input_token_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_token_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    error_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        default=dict,
    )

    task_executions: Mapped[list["TaskExecution"]] = relationship(
        back_populates="agent_execution",
        cascade="all, delete-orphan",
    )
    telemetry_events: Mapped[list["TelemetryEvent"]] = relationship(
        back_populates="agent_execution",
        cascade="all, delete-orphan",
    )


class TaskExecution(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Execution record for an individual task assigned to an agent."""

    __tablename__ = "task_executions"
    __table_args__ = (
        Index("ix_task_executions_agent_started", "agent_id", "started_at"),
    )

    agent_execution_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agent_executions.id", ondelete="CASCADE"),
        nullable=False,
    )
    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    task_name: Mapped[str] = mapped_column(String(256), nullable=False)
    task_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=TaskStatus.STARTED.value,
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    output_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    output_embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)
    quality_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    token_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        default=dict,
    )

    agent_execution: Mapped[AgentExecution] = relationship(back_populates="task_executions")
    tool_executions: Mapped[list["ToolExecution"]] = relationship(
        back_populates="task_execution",
        cascade="all, delete-orphan",
    )


class ToolExecution(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Execution record for a tool invocation by an agent."""

    __tablename__ = "tool_executions"
    __table_args__ = (
        Index("ix_tool_executions_tool_started", "tool_name", "started_at"),
    )

    task_execution_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("task_executions.id", ondelete="CASCADE"),
        nullable=True,
    )
    agent_execution_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agent_executions.id", ondelete="CASCADE"),
        nullable=False,
    )
    tool_name: Mapped[str] = mapped_column(String(128), nullable=False)
    tool_version: Mapped[str | None] = mapped_column(String(32), nullable=True)
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=ToolStatus.STARTED.value,
    )
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    input_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    result_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        default=dict,
    )

    task_execution: Mapped[TaskExecution | None] = relationship(back_populates="tool_executions")


class TelemetryEvent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Normalized, redacted telemetry event stored for analysis and timelines."""

    __tablename__ = "telemetry_events"
    __table_args__ = (
        Index("ix_telemetry_events_agent_ts", "agent_id", "timestamp"),
        Index("ix_telemetry_events_correlation", "correlation_id"),
    )

    agent_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="SET NULL"),
        nullable=True,
    )
    agent_execution_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agent_executions.id", ondelete="SET NULL"),
        nullable=True,
    )
    event_type: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    event_source: Mapped[str] = mapped_column(String(32), nullable=False)
    severity: Mapped[str] = mapped_column(String(16), nullable=False, default="info")
    otel_trace_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    otel_span_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    correlation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    payload: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)

    agent_execution: Mapped[AgentExecution | None] = relationship(
        back_populates="telemetry_events"
    )


class AgentMessage(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Recorded communication event between two agents."""

    __tablename__ = "agent_messages"
    __table_args__ = (
        Index("ix_agent_messages_sender_receiver", "sender_agent_id", "receiver_agent_id"),
        Index("ix_agent_messages_timestamp", "timestamp"),
    )

    sender_agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    receiver_agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    agent_execution_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agent_executions.id", ondelete="SET NULL"),
        nullable=True,
    )
    coral_thread_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    message_type: Mapped[str] = mapped_column(String(64), nullable=False, default="handoff")
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    content_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_embedding: Mapped[list[float] | None] = mapped_column(Vector(1536), nullable=True)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    metadata_: Mapped[dict[str, Any]] = mapped_column(
        "metadata",
        JSONB,
        nullable=False,
        default=dict,
    )
