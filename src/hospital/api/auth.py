"""Roteador de autenticação (/auth)."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from hospital.core.deps import AuthServiceDep, CurrentUser, require_role
from hospital.domain.enums import UserRole
from hospital.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=TokenResponse)
async def login(payload: LoginRequest, service: AuthServiceDep) -> TokenResponse:
    """Autenticar credenciais e emitir um token de acesso JWT."""
    token = await service.login(payload.username, payload.password)
    return TokenResponse(access_token=token)


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    service: AuthServiceDep,
    _: Annotated[CurrentUser, Depends(require_role(UserRole.ADMIN))],
) -> UserResponse:
    """Registrar um novo usuário (exclusivo de administradores)."""
    user = await service.register(payload.username, payload.password, payload.role)
    return UserResponse(id=user.id, username=user.username, role=UserRole(user.role))
