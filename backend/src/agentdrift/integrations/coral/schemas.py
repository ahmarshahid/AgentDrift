"""Schemas for Coral Protocol MCP communication."""

from datetime import UTC, datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class CoralConnectionState(StrEnum):
    """Connection health state for Coral Protocol integration."""

    CONNECTED = "connected"
    DEGRADED_COMMUNICATION = "degraded_communication"
    DISCONNECTED = "disconnected"


class CoralThread(BaseModel):
    """Representation of a Coral communication thread."""

    thread_id: str
    name: str
    participants: list[str] = Field(default_factory=list)
    state: str = "Open"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class CoralMessage(BaseModel):
    """Structured message exchanged in a Coral thread."""

    thread_id: str
    sender: str
    content: str
    mentions: list[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
