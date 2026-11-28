"""FastAPI router for the agents domain."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from agentdrift.db.session import get_db
from agentdrift.modules.agents.enums import AgentNetwork
from agentdrift.modules.agents.exceptions import AgentNotFoundError
from agentdrift.modules.agents.schemas import (
    AgentCreate,
    AgentDetailResponse,
    AgentResponse,
)
from agentdrift.modules.agents.service import AgentService

router = APIRouter(prefix="/agents", tags=["agents"])


@router.post("/", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def register_agent(
    payload: AgentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AgentResponse:
    """Register a new agent."""
    service = AgentService(db)
    return await service.register_agent(payload)


@router.get("/", response_model=list[AgentResponse])
async def list_agents(
    db: Annotated[AsyncSession, Depends(get_db)],
    network: Annotated[AgentNetwork | None, Query()] = None,
) -> list[AgentResponse]:
    """List registered agents, optionally filtered by network."""
    service = AgentService(db)
    return await service.list_agents(network=network)


@router.get("/{agent_id}/", response_model=AgentDetailResponse)
async def get_agent(
    agent_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AgentDetailResponse:
    """Fetch detailed agent profile, active configuration, and role contract."""
    service = AgentService(db)
    try:
        return await service.get_agent_detail(agent_id)
    except AgentNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc
