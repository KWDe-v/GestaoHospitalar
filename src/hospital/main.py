"""Application factory and ASGI entrypoint for Gestão Hospitalar."""
from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from hospital import __version__
from hospital.api import (
    appointments_router,
    auth_router,
    patients_router,
    practitioners_router,
    prescriptions_router,
    records_router,
)
from hospital.config import get_settings
from hospital.core.exceptions import register_exception_handlers
from hospital.db.mongo import create_client, get_database
from hospital.logging import configure_logging, get_logger
from hospital.repositories.motor import build_motor_repositories
from hospital.services.auth_service import AuthService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Ciclo de vida: conectar ao MongoDB e semear o administrador.

    Se ``app.state.repositories`` já estiver definido (por exemplo, injetado
    por testes com repositórios in-memory), a conexão real é ignorada.
    """
    settings = get_settings()
    log = get_logger(__name__)
    client = None
    if not getattr(app.state, "repositories", None):
        client = create_client(settings)
        app.state.repositories = build_motor_repositories(get_database(client, settings))
        log.info("db.connected", mongo_db=settings.mongo_db)

    auth_service = AuthService(app.state.repositories.users, settings)
    await auth_service.ensure_admin_seed()
    log.info("app.ready", app=settings.app_name, version=__version__)
    try:
        yield
    finally:
        if client is not None:
            client.close()
            log.info("db.disconnected")


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_json)
    log = get_logger(__name__)

    app = FastAPI(title=settings.app_name, version=__version__, lifespan=lifespan)
    register_exception_handlers(app)

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        """Liveness probe."""
        return {"status": "ok"}

    @app.get("/version", tags=["system"])
    async def version() -> dict[str, str]:
        """Expose the running service version."""
        return {"name": settings.app_name, "version": __version__}

    app.include_router(auth_router)
    app.include_router(patients_router)
    app.include_router(practitioners_router)
    app.include_router(appointments_router)
    app.include_router(records_router)
    app.include_router(prescriptions_router)

    log.info("app.startup", app=settings.app_name, version=__version__,
             environment=settings.environment)
    return app


app = create_app()
