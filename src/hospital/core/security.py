"""Segurança: hashing de senhas (PBKDF2) e tokens JWT.

O hashing usa apenas a biblioteca padrão (``hashlib.pbkdf2_hmac``) para não
introduzir dependências nativas. Os tokens são assinados com HS256 via PyJWT.
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt

from hospital.config import Settings
from hospital.domain.errors import AuthenticationError

_PBKDF2_ROUNDS = 240_000
_SALT_BYTES = 16


def hash_password(password: str) -> str:
    """Gerar hash PBKDF2-HMAC-SHA256 no formato ``pbkdf2_sha256$rounds$salt$hash``."""
    salt = secrets.token_bytes(_SALT_BYTES)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, _PBKDF2_ROUNDS)
    return f"pbkdf2_sha256${_PBKDF2_ROUNDS}${salt.hex()}${derived.hex()}"


def verify_password(password: str, encoded: str) -> bool:
    """Verificar uma senha contra o hash armazenado, em tempo constante."""
    try:
        algorithm, rounds_text, salt_hex, hash_hex = encoded.split("$")
    except ValueError:
        return False
    if algorithm != "pbkdf2_sha256":
        return False
    derived = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), int(rounds_text)
    )
    return hmac.compare_digest(derived.hex(), hash_hex)


def create_access_token(subject: str, role: str, settings: Settings) -> str:
    """Emitir um JWT de acesso com ``sub``, ``role`` e expiração."""
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=settings.access_token_ttl_seconds)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str, settings: Settings) -> dict[str, Any]:
    """Validar e decodificar um JWT; erros viram :class:`AuthenticationError`."""
    try:
        decoded: dict[str, Any] = jwt.decode(
            token, settings.jwt_secret, algorithms=[settings.jwt_algorithm]
        )
    except jwt.PyJWTError as exc:
        raise AuthenticationError("Token inválido ou expirado") from exc
    return decoded
