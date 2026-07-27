"""Fixtures compartilhadas: app com repositórios in-memory e cliente ASGI.

Os testes não exigem MongoDB em execução: um contêiner
:func:`build_memory_repositories` é injetado em ``app.state.repositories``,
o que também faz o ``lifespan`` pular qualquer conexão real.
"""
from __future__ import annotations

from collections.abc import AsyncIterator

import pytest

pytest.importorskip("httpx")
pytest.importorskip("fastapi")

import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from hospital.config import get_settings
from hospital.domain.enums import UserRole
from hospital.main import create_app
from hospital.repositories.base import Repositories
from hospital.repositories.memory import build_memory_repositories
from hospital.services.auth_service import AuthService


@pytest_asyncio.fixture
async def repositories() -> Repositories:
    """Contêiner de repositórios totalmente in-memory com usuários semeados."""
    repos = build_memory_repositories()
    auth = AuthService(repos.users, get_settings())
    await auth.register("admin", "admin123", UserRole.ADMIN)
    await auth.register("doctor", "doctor123", UserRole.PRACTITIONER)
    await auth.register("staff", "staff123", UserRole.STAFF)
    return repos


@pytest_asyncio.fixture
async def client(repositories: Repositories) -> AsyncIterator[AsyncClient]:
    """Cliente HTTP assíncrono ligado à app via ASGITransport."""
    app = create_app()
    app.state.repositories = repositories
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client


async def _token(client: AsyncClient, username: str, password: str) -> str:
    """Autenticar e devolver o token de acesso."""
    response = await client.post(
        "/auth/token", json={"username": username, "password": password}
    )
    assert response.status_code == 200, response.text
    token: str = response.json()["access_token"]
    return token


@pytest_asyncio.fixture
async def admin_headers(client: AsyncClient) -> dict[str, str]:
    """Cabeçalho Authorization para o administrador semeado."""
    return {"Authorization": f"Bearer {await _token(client, 'admin', 'admin123')}"}


@pytest_asyncio.fixture
async def doctor_headers(client: AsyncClient) -> dict[str, str]:
    """Cabeçalho Authorization para o profissional semeado."""
    return {"Authorization": f"Bearer {await _token(client, 'doctor', 'doctor123')}"}
