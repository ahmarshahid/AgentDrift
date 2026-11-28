"""API v1 router aggregation."""

from fastapi import APIRouter

from agentdrift.modules.agents.router import router as agents_router
from agentdrift.modules.telemetry.router import router as executions_router

api_v1_router = APIRouter()
api_v1_router.include_router(agents_router)
api_v1_router.include_router(executions_router)
