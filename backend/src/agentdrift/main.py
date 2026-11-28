"""FastAPI application entrypoint."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agentdrift import __version__
from agentdrift.api.v1.health import router as health_router
from agentdrift.api.v1.router import api_v1_router
from agentdrift.core.config import get_settings
from agentdrift.core.lifespan import lifespan


def create_app() -> FastAPI:
    """Construct and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        description=(
            "Communication-Aware Behavioral Drift Detection and Adaptive Recovery "
            "for Multi-Agent AI Systems"
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(api_v1_router, prefix=settings.api_v1_prefix)

    return app


app = create_app()
