"""Sensitive-data redaction and payload hashing for telemetry."""

import hashlib
import re
from typing import Any

_SENSITIVE_KEY_MARKERS = (
    "api_key",
    "apikey",
    "secret",
    "password",
    "token",
    "authorization",
    "credential",
    "private_key",
)

_SECRET_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"sk-[A-Za-z0-9_-]{12,}"),
    re.compile(r"Bearer\s+[A-Za-z0-9._-]+", re.IGNORECASE),
    re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*\S+"),
)

REDACTED = "[REDACTED]"


def hash_payload(value: Any) -> str:
    """Return a deterministic SHA-256 hex digest of a payload without storing raw data."""
    text = str(value)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def redact_text(text: str, *, max_length: int = 500) -> str:
    """Redact common secret patterns and truncate overly long strings."""
    cleaned = text
    for pattern in _SECRET_PATTERNS:
        cleaned = pattern.sub(REDACTED, cleaned)
    if len(cleaned) > max_length:
        return f"{cleaned[:max_length]}...[TRUNCATED]"
    return cleaned


def redact_dict(data: dict[str, Any], *, max_text_length: int = 500) -> dict[str, Any]:
    """Recursively redact sensitive keys and secret patterns in a dictionary."""
    sanitized: dict[str, Any] = {}
    for key, val in data.items():
        lowered = key.lower()
        if any(marker in lowered for marker in _SENSITIVE_KEY_MARKERS):
            sanitized[key] = REDACTED
        elif isinstance(val, dict):
            sanitized[key] = redact_dict(val, max_text_length=max_text_length)
        elif isinstance(val, list):
            sanitized[key] = [
                redact_dict(item, max_text_length=max_text_length)
                if isinstance(item, dict)
                else (
                    redact_text(item, max_length=max_text_length)
                    if isinstance(item, str)
                    else item
                )
                for item in val
            ]
        elif isinstance(val, str):
            sanitized[key] = redact_text(val, max_length=max_text_length)
        else:
            sanitized[key] = val
    return sanitized
