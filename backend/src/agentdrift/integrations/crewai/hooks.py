"""CrewAI execution hooks for intercepting LLM and tool calls."""

from typing import Any

from crewai.hooks import (
    LLMCallHookContext,
    ToolCallHookContext,
    register_after_llm_call_hook,
    register_before_tool_call_hook,
)

from agentdrift.core.logging import get_logger
from agentdrift.instrumentation.redaction import hash_payload

logger = get_logger(__name__)


def _log_tool_call_hook(context: ToolCallHookContext) -> bool | None:
    """Log redacted tool invocation metadata without blocking normal execution."""
    tool_name = getattr(context, "tool_name", "unknown")
    tool_input = getattr(context, "tool_input", None)
    logger.info(
        "hook_tool_call",
        tool_name=str(tool_name),
        input_hash=hash_payload(tool_input) if tool_input is not None else None,
    )
    return None


def _log_llm_call_hook(context: LLMCallHookContext) -> str | None:
    """Log LLM call completion metadata without modifying the response."""
    response = getattr(context, "response", None)
    logger.info(
        "hook_llm_call_completed",
        has_response=response is not None,
        response_hash=hash_payload(response) if response is not None else None,
    )
    return None


def register_telemetry_hooks() -> dict[str, Any]:
    """Register AgentDrift's global LLM and tool telemetry hooks with CrewAI."""
    register_before_tool_call_hook(_log_tool_call_hook)
    register_after_llm_call_hook(_log_llm_call_hook)
    return {
        "before_tool_call": _log_tool_call_hook,
        "after_llm_call": _log_llm_call_hook,
    }
