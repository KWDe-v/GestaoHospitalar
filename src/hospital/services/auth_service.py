"""Serviço de autenticação e gestão de usuários."""
from __future__ import annotations

from hospital.config import Settings
from hospital.core.security import create_access_token, hash_password, verify_password
from hospital.domain.entities import User
from hospital.domain.enums import UserRole
from hospital.domain.errors import AuthenticationError, DuplicateEntityError
from hospital.repositories.base import UserRepository


class AuthService:
    """Casos de uso de autenticação: registro, login e emissão de token."""

    def __init__(self, users: UserRepository, settings: Settings) -> None:
        self._users = users
        self._settings = settings

    async def register(
        self, username: str, password: str, role: UserRole = UserRole.STAFF
    ) -> User:
        """Registrar um novo usuário, rejeitando ``username`` duplicado."""
        if await self._users.get_by_username(username) is not None:
            raise DuplicateEntityError("Usuário", "username", username)
        user = User(username=username, password_hash=hash_password(password), role=role)
        return await self._users.add(user)

    async def authenticate(self, username: str, password: str) -> User:
        """Validar credenciais e devolver o usuário autenticado."""
        user = await self._users.get_by_username(username)
        if user is None or not verify_password(password, user.password_hash):
            raise AuthenticationError("Credenciais inválidas")
        return user

    async def login(self, username: str, password: str) -> str:
        """Autenticar e emitir um token de acesso JWT."""
        user = await self.authenticate(username, password)
        return create_access_token(user.username, str(user.role), self._settings)

    async def ensure_admin_seed(self) -> None:
        """Semear o administrador padrão quando não houver usuários."""
        if not await self._users.list_all():
            await self.register(
                self._settings.admin_username,
                self._settings.admin_password,
                UserRole.ADMIN,
            )
