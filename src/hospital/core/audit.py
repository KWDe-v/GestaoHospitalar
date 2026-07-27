"""Auditoria e anonimização (conformidade LGPD).

Registra acessos a dados sensíveis com structlog, aplicando mascaramento de
identificadores pessoais para evitar vazamento em logs. A auditoria nunca
grava o dado pessoal em claro; apenas uma referência anonimizada.
"""
from __future__ import annotations

from hospital.logging import get_logger

_log = get_logger("hospital.audit")


def anonymize(value: str | None) -> str:
    """Mascarar um identificador pessoal preservando apenas dígitos de borda.

    Exemplos: ``"12345678900" -> "12*******00"``; valores curtos viram ``"***"``.
    Usado para não registrar documentos/CPF em claro nos logs de auditoria.
    """
    if not value:
        return "***"
    if len(value) <= 4:
        return "***"
    return f"{value[:2]}{'*' * (len(value) - 4)}{value[-2:]}"


def record_access(
    *, actor: str, action: str, resource: str, resource_id: str, subject: str | None = None
) -> None:
    """Emitir um evento de auditoria estruturado para acesso sensível."""
    _log.info(
        "audit.access",
        actor=actor,
        action=action,
        resource=resource,
        resource_id=resource_id,
        subject=anonymize(subject),
    )
