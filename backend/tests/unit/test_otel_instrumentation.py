"""Unit tests for OpenTelemetry instrumentation with gen_ai.* semantic conventions."""

from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from agentdrift.instrumentation.otel import AgentDriftTracer


def test_otel_tracer_emits_genai_span_attributes() -> None:
    """AgentDriftTracer records gen_ai.* attributes and correlation ID."""
    exporter = InMemorySpanExporter()
    tracer = AgentDriftTracer(exporter=exporter)

    with tracer.start_agent_span(
        operation="invoke_agent",
        agent_name="swe-developer",
        correlation_id="corr-123",
        attributes={"gen_ai.request.model": "gpt-4o-mini"},
    ) as span:
        trace_id, span_id = tracer.get_trace_context(span)
        assert len(trace_id) == 32
        assert len(span_id) == 16

    spans = exporter.get_finished_spans()
    assert len(spans) == 1
    attrs = dict(spans[0].attributes or {})
    assert attrs["gen_ai.operation.name"] == "invoke_agent"
    assert attrs["gen_ai.agent.name"] == "swe-developer"
    assert attrs["agentdrift.correlation_id"] == "corr-123"
    assert attrs["gen_ai.request.model"] == "gpt-4o-mini"
    tracer.shutdown()
