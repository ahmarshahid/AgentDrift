"""Framework-independent OpenTelemetry instrumentation with GenAI semantic conventions."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, SpanExporter
from opentelemetry.trace import Span, Status, StatusCode, Tracer

from agentdrift.core.config import Settings, get_settings


class AgentDriftTracer:
    """OpenTelemetry tracer wrapper aligned with gen_ai.* semantic conventions."""

    def __init__(
        self,
        settings: Settings | None = None,
        exporter: SpanExporter | None = None,
    ) -> None:
        self._settings = settings or get_settings()
        resource = Resource.create({"service.name": self._settings.otel_service_name})
        self._provider = TracerProvider(resource=resource)
        if exporter is not None:
            self._provider.add_span_processor(SimpleSpanProcessor(exporter))
        self._tracer: Tracer = self._provider.get_tracer("agentdrift.instrumentation")

    @contextmanager
    def start_agent_span(
        self,
        *,
        operation: str,
        agent_name: str,
        correlation_id: str,
        framework: str = "crewai",
        attributes: dict[str, Any] | None = None,
    ) -> Iterator[Span]:
        """Start an OpenTelemetry span for an agent, task, tool, or LLM operation."""
        span_name = f"{operation} {agent_name}"
        with self._tracer.start_as_current_span(span_name) as span:
            span.set_attribute("gen_ai.operation.name", operation)
            span.set_attribute("gen_ai.agent.name", agent_name)
            span.set_attribute("gen_ai.system", framework)
            span.set_attribute("agentdrift.correlation_id", correlation_id)
            if attributes:
                for key, value in attributes.items():
                    if value is not None:
                        span.set_attribute(key, value)
            try:
                yield span
            except Exception as exc:
                span.set_status(Status(StatusCode.ERROR, str(exc)))
                span.record_exception(exc)
                raise

    @staticmethod
    def get_trace_context(span: Span) -> tuple[str, str]:
        """Return formatted (trace_id, span_id) hex strings for persistence."""
        ctx = span.get_span_context()
        return format(ctx.trace_id, "032x"), format(ctx.span_id, "016x")

    def shutdown(self) -> None:
        """Flush and shut down the underlying TracerProvider."""
        self._provider.shutdown()
