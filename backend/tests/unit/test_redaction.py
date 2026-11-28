"""Unit tests for telemetry redaction and hashing."""

from agentdrift.instrumentation.redaction import REDACTED, hash_payload, redact_dict, redact_text


def test_hash_payload_is_deterministic_and_non_reversible() -> None:
    """hash_payload returns a consistent SHA-256 hex digest."""
    digest1 = hash_payload({"query": "secret password"})
    digest2 = hash_payload({"query": "secret password"})
    assert digest1 == digest2
    assert len(digest1) == 64
    assert "secret" not in digest1


def test_redact_text_masks_api_keys_and_bearer_tokens() -> None:
    """Common API keys and Bearer tokens are stripped from strings."""
    raw = "Using key sk-abcdef1234567890 and Bearer my.jwt.token"
    cleaned = redact_text(raw)
    assert "sk-abcdef1234567890" not in cleaned
    assert "my.jwt.token" not in cleaned
    assert REDACTED in cleaned


def test_redact_dict_masks_sensitive_keys_recursively() -> None:
    """Nested dictionaries mask sensitive keys while keeping safe fields."""
    raw = {
        "tool_name": "code_editor",
        "openai_api_key": "sk-1234567890abcdef",
        "nested": {"authorization": "Bearer xyz123", "status": "ok"},
    }
    cleaned = redact_dict(raw)
    assert cleaned["tool_name"] == "code_editor"
    assert cleaned["openai_api_key"] == REDACTED
    assert cleaned["nested"]["authorization"] == REDACTED
    assert cleaned["nested"]["status"] == "ok"
