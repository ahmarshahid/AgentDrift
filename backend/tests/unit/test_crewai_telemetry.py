"""Unit tests for CrewAI event listener normalization and correlation."""

import uuid
from types import SimpleNamespace

from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from agentdrift.instrumentation.otel import AgentDriftTracer
from agentdrift.instrumentation.redaction import REDACTED
from agentdrift.integrations.crewai.event_listener import (
    AgentDriftEventListener,
    set_correlation_id,
)
from agentdrift.modules.telemetry.enums import TelemetrySource


def test_event_listener_normalizes_and_redacts_events() -> None:
    """EventListener normalizes events, assigns correlation IDs, and redacts secrets."""
    exporter = InMemorySpanExporter()
    tracer = AgentDriftTracer(exporter=exporter)
    listener = AgentDriftEventListener(tracer=tracer)

    corr_id = uuid.uuid4()
    set_correlation_id(corr_id)

    fake_source = SimpleNamespace(role="developer")
    fake_event = SimpleNamespace(
        tool_name="code_editor",
        tool_args={"api_key": "sk-secret1234567890", "path": "main.py"},
        error="Failed with key sk-secret1234567890",
    )

    recorded = listener.record_event(
        event_name="tool.error",
        source=fake_source,
        event=fake_event,
        severity="error",
    )

    assert recorded.correlation_id == corr_id
    assert recorded.event_type == "tool.error"
    assert recorded.event_source == TelemetrySource.CREWAI
    assert recorded.otel_trace_id is not None
    assert "sk-secret1234567890" not in str(recorded.payload)
    assert REDACTED in recorded.payload["error"]
    assert "tool_args_hash" in recorded.payload

    drained = listener.drain_events()
    assert len(drained) == 1
    assert len(listener.drain_events()) == 0
    tracer.shutdown()
