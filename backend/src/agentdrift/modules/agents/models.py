"""SQLAlchemy 2 persistence models for agents, configurations, and role contracts."""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from agentdrift.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from agentdrift.modules.agents.enums import AgentNetwork, AgentStatus


class Agent(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Registered AI agent monitored or participating in monitoring."""

    __tablename__ = "agents"

    name: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    role: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    framework: Mapped[str] = mapped_column(String(64), nullable=False, default="crewai")
    network: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=AgentNetwork.MONITORED.value,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default=AgentStatus.HEALTHY.value,
        index=True,
    )

    configurations: Mapped[list["AgentConfiguration"]] = relationship(
        back_populates="agent",
        cascade="all, delete-orphan",
        order_by="AgentConfiguration.version.desc()",
    )
    role_contracts: Mapped[list["AgentRoleContract"]] = relationship(
        back_populates="agent",
        cascade="all, delete-orphan",
        order_by="AgentRoleContract.version.desc()",
    )


class AgentConfiguration(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Versioned configuration snapshot for an agent."""

    __tablename__ = "agent_configurations"
    __table_args__ = (
        UniqueConstraint("agent_id", "version", name="uq_agent_config_version"),
        Index("ix_agent_config_active", "agent_id", "is_active"),
    )

    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    model_id: Mapped[str] = mapped_column(String(128), nullable=False)
    system_prompt_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    tool_config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    parameters: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    approved_by: Mapped[str | None] = mapped_column(String(128), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    agent: Mapped[Agent] = relationship(back_populates="configurations")


class AgentRoleContract(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Explicit role contract defining allowed and prohibited behaviors."""

    __tablename__ = "agent_role_contracts"
    __table_args__ = (
        UniqueConstraint("agent_id", "version", name="uq_agent_role_contract_version"),
        Index("ix_agent_role_contract_active", "agent_id", "is_active"),
    )

    agent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("agents.id", ondelete="CASCADE"),
        nullable=False,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    responsibilities: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    approved_tools: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    prohibited_actions: Mapped[list[str]] = mapped_column(JSONB, nullable=False, default=list)
    expected_output_schema: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict
    )
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    approved_by: Mapped[str | None] = mapped_column(String(128), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    agent: Mapped[Agent] = relationship(back_populates="role_contracts")
