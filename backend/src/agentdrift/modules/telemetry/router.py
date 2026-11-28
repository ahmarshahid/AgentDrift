"""FastAPI router for execution telemetry and timelines."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from agentdrift.db.session import get_db
from agentdrift.modules.telemetry.schemas import (
    AgentExecutionResponse,
    ExecutionTimelineResponse,
)
from agentdrift.modules.telemetry.service import ExecutionNotFoundError, TelemetryService

router = APIRouter(prefix="/executions", tags=["executions"])


@router.get("/", response_model=list[AgentExecutionResponse])
async def list_executions(
    db: Annotated[AsyncSession, Depends(get_db)],
    agent_id: Annotated[uuid.UUID | None, Query()] = None,
    limit: Annotated[int, Query(ge=1, le=200)] = 50,
) -> list[AgentExecutionResponse]:
    """List recent agent executions."""
    service = TelemetryService(db)
    return await service.list_executions(agent_id=agent_id, limit=limit)


@router.get("/{execution_id}/", response_model=AgentExecutionResponse)
async def get_execution(
    execution_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AgentExecutionResponse:
    """Fetch an agent execution by ID."""
    service = TelemetryService(db)
    try:
        return await service.get_execution(execution_id)
    except ExecutionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc


@router.get("/{execution_id}/timeline/", response_model=ExecutionTimelineResponse)
async def get_execution_timeline(
    execution_id: uuid.UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ExecutionTimelineResponse:
    """Fetch chronological tasks and telemetry events for an execution."""
    service = TelemetryService(db)
    try:
        return await service.get_execution_timeline(execution_id)
    except ExecutionNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.message,
        ) from exc
