"""Esquemas de autenticação."""
from __future__ import annotations

from pydantic import BaseModel, Field

from hospital.domain.enums import UserRole


class LoginRequest(BaseModel):
    """Credenciais para emissão de token."""

    username: str = Field(min_length=1)
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    """Token de acesso emitido."""

    access_token: str
    token_type: str = "bearer"


class RegisterRequest(BaseModel):
    """Dados para registro de um novo usuário (operação de administrador)."""

    username: str = Field(min_length=3)
    password: str = Field(min_length=6)
    role: UserRole = UserRole.STAFF


class UserResponse(BaseModel):
    """Representação pública de um usuário (sem hash de senha)."""

    id: str
    username: str
    role: UserRole
