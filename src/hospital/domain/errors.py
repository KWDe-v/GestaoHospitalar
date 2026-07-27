"""Erros de domínio explícitos, independentes de framework."""
from __future__ import annotations


class DomainError(Exception):
    """Erro base do domínio hospitalar."""


class EntityNotFoundError(DomainError):
    """Entidade solicitada não existe no repositório."""

    def __init__(self, entity: str, identifier: str) -> None:
        self.entity = entity
        self.identifier = identifier
        super().__init__(f"{entity} '{identifier}' não encontrado(a)")


class DuplicateEntityError(DomainError):
    """Violação de unicidade (ex.: usuário já existente)."""

    def __init__(self, entity: str, field: str, value: str) -> None:
        self.entity = entity
        self.field = field
        self.value = value
        super().__init__(f"{entity} com {field} '{value}' já existe")


class ValidationError(DomainError):
    """Regra de negócio violada em dados de entrada."""


class ScheduleConflictError(DomainError):
    """Nova consulta conflita com um horário já reservado."""

    def __init__(self, practitioner_id: str) -> None:
        self.practitioner_id = practitioner_id
        super().__init__(
            f"Conflito de agenda para o profissional '{practitioner_id}'"
        )


class DrugInteractionError(DomainError):
    """Prescrição contém par de medicamentos com interação conhecida."""

    def __init__(self, pairs: list[tuple[str, str]]) -> None:
        self.pairs = pairs
        readable = ", ".join(f"{a} + {b}" for a, b in pairs)
        super().__init__(f"Interação medicamentosa detectada: {readable}")


class AuthenticationError(DomainError):
    """Credenciais inválidas ou token não autenticável."""


class AuthorizationError(DomainError):
    """Usuário autenticado sem permissão para a operação."""
