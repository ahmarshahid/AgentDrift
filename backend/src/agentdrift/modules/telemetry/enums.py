"""Domain enumerations for the telemetry module."""

from enum import StrEnum


class ExecutionStatus(StrEnum):
    """Status of an agent execution."""

    STARTED = "started"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskStatus(StrEnum):
    """Status of a task execution."""

    STARTED = "started"
    COMPLETED = "completed"
    FAILED = "failed"


class ToolStatus(StrEnum):
    """Status of a tool invocation."""

    STARTED = "started"
    COMPLETED = "completed"
    FAILED = "failed"


class TelemetrySource(StrEnum):
    """Origin of a normalized telemetry event."""

    CREWAI = "crewai"
    OTEL = "otel"
    HOOK = "hook"
    CORAL = "coral"
