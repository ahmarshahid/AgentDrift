"""Pydantic request and response schemas for the agents domain."""

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from agentdrift.modules.agents.enums import AgentNetwork, AgentStatus


class AgentRoleContractCreate(BaseModel):
    """Payload for defining an agent's role contract."""

    responsibilities: list[str] = Field(min_length=1)
    approved_tools: list[str] = Field(default_factory=list)
    prohibited_actions: list[str] = Field(default_factory=list)
    expected_output_schema: dict[str, Any] = Field(default_factory=dict)
    approved_by: str | None = None


class AgentRoleContractResponse(BaseModel):
    """Serialized role contract."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    agent_id: uuid.UUID
    version: int
    responsibilities: list[str]
    approved_tools: list[str]
    prohibited_actions: list[str]
    expected_output_schema: dict[str, Any]
    is_active: bool
    approved_by: str | None
    approved_at: datetime | None
    created_at: datetime


class AgentConfigurationResponse(BaseModel):
    """Serialized agent configuration snapshot."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    agent_id: uuid.UUID
    version: int
    model_id: str
    system_prompt_hash: str
    tool_config: dict[str, Any]
    parameters: dict[str, Any]
    is_active: bool
    approved_by: str | None
    approved_at: datetime | None
    created_at: datetime


class AgentCreate(BaseModel):
    """Request payload for registering a new agent."""

    name: str = Field(min_length=1, max_length=128)
    role: str = Field(min_length=1, max_length=64)
    framework: str = Field(default="crewai", max_length=64)
    network: AgentNetwork = AgentNetwork.MONITORED
    model_id: str | None = Field(default=None, max_length=128)
    system_prompt_hash: str = Field(default="uninitialized", max_length=64)
    role_contract: AgentRoleContractCreate | None = None


class AgentResponse(BaseModel):
    """Serialized agent summary."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    role: str
    framework: str
    network: AgentNetwork
    status: AgentStatus
    created_at: datetime
    updated_at: datetime


class AgentDetailResponse(AgentResponse):
    """Detailed agent response including active configuration and role contract."""

    active_configuration: AgentConfigurationResponse | None = None
    active_role_contract: AgentRoleContractResponse | None = None
