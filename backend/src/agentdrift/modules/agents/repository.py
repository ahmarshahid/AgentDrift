"""Database repository for the agents domain."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from agentdrift.modules.agents.models import Agent, AgentConfiguration, AgentRoleContract


class AgentRepository:
    """Persistence boundary for Agent, AgentConfiguration, and AgentRoleContract."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_agents(self, network: str | None = None) -> list[Agent]:
        """Return all registered agents, optionally filtered by network."""
        stmt = select(Agent).order_by(Agent.created_at.asc())
        if network is not None:
            stmt = stmt.where(Agent.network == network)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_id(self, agent_id: uuid.UUID) -> Agent | None:
        """Fetch an agent by UUID with configurations and role contracts loaded."""
        stmt = (
            select(Agent)
            .where(Agent.id == agent_id)
            .options(
                selectinload(Agent.configurations),
                selectinload(Agent.role_contracts),
            )
        )
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Agent | None:
        """Fetch an agent by unique name."""
        stmt = select(Agent).where(Agent.name == name)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(
        self,
        agent: Agent,
        configuration: AgentConfiguration | None = None,
        role_contract: AgentRoleContract | None = None,
    ) -> Agent:
        """Persist a new agent along with optional initial configuration and role contract."""
        self._session.add(agent)
        if configuration is not None:
            self._session.add(configuration)
        if role_contract is not None:
            self._session.add(role_contract)
        await self._session.commit()
        await self._session.refresh(agent)
        return agent
