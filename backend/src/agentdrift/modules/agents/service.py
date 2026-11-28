"""Application service for agent registration and lifecycle management."""

import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from agentdrift.core.config import get_settings
from agentdrift.modules.agents.enums import AgentNetwork, AgentStatus
from agentdrift.modules.agents.exceptions import AgentNotFoundError
from agentdrift.modules.agents.models import Agent, AgentConfiguration, AgentRoleContract
from agentdrift.modules.agents.repository import AgentRepository
from agentdrift.modules.agents.schemas import (
    AgentConfigurationResponse,
    AgentCreate,
    AgentDetailResponse,
    AgentResponse,
    AgentRoleContractResponse,
)


class AgentService:
    """Coordinates agent registration, lookup, and role contract retrieval."""

    def __init__(self, session: AsyncSession) -> None:
        self._repo = AgentRepository(session)
        self._settings = get_settings()

    async def list_agents(self, network: AgentNetwork | None = None) -> list[AgentResponse]:
        """List registered agents."""
        agents = await self._repo.list_agents(network=network.value if network else None)
        return [AgentResponse.model_validate(a) for a in agents]

    async def get_agent_detail(self, agent_id: uuid.UUID) -> AgentDetailResponse:
        """Retrieve detailed agent information including active config and role contract."""
        agent = await self._repo.get_by_id(agent_id)
        if agent is None:
            raise AgentNotFoundError(str(agent_id))

        active_config = next((c for c in agent.configurations if c.is_active), None)
        active_contract = next((rc for rc in agent.role_contracts if rc.is_active), None)

        return AgentDetailResponse(
            id=agent.id,
            name=agent.name,
            role=agent.role,
            framework=agent.framework,
            network=AgentNetwork(agent.network),
            status=AgentStatus(agent.status),
            created_at=agent.created_at,
            updated_at=agent.updated_at,
            active_configuration=(
                AgentConfigurationResponse.model_validate(active_config)
                if active_config
                else None
            ),
            active_role_contract=(
                AgentRoleContractResponse.model_validate(active_contract)
                if active_contract
                else None
            ),
        )

    async def register_agent(self, payload: AgentCreate) -> AgentResponse:
        """Register a new agent with optional initial configuration and role contract."""
        existing = await self._repo.get_by_name(payload.name)
        if existing is not None:
            return AgentResponse.model_validate(existing)

        now = datetime.now(UTC)
        agent_id = uuid.uuid4()
        agent = Agent(
            id=agent_id,
            name=payload.name,
            role=payload.role,
            framework=payload.framework,
            network=payload.network.value,
            status=AgentStatus.HEALTHY.value,
        )

        config = AgentConfiguration(
            agent_id=agent_id,
            version=1,
            model_id=payload.model_id or self._settings.default_llm_model,
            system_prompt_hash=payload.system_prompt_hash,
            is_active=True,
            approved_by="system",
            approved_at=now,
        )

        contract: AgentRoleContract | None = None
        if payload.role_contract is not None:
            contract = AgentRoleContract(
                agent_id=agent_id,
                version=1,
                responsibilities=payload.role_contract.responsibilities,
                approved_tools=payload.role_contract.approved_tools,
                prohibited_actions=payload.role_contract.prohibited_actions,
                expected_output_schema=payload.role_contract.expected_output_schema,
                is_active=True,
                approved_by=payload.role_contract.approved_by or "system",
                approved_at=now,
            )

        created = await self._repo.create(agent, configuration=config, role_contract=contract)
        return AgentResponse.model_validate(created)
