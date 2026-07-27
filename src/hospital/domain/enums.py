"""Enumerações do domínio hospitalar."""
from __future__ import annotations

from enum import StrEnum


class Sex(StrEnum):
    """Sexo biológico registrado no cadastro do paciente."""

    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class UserRole(StrEnum):
    """Papéis de autorização suportados pela API."""

    ADMIN = "admin"
    PRACTITIONER = "practitioner"
    STAFF = "staff"


class AppointmentStatus(StrEnum):
    """Estados possíveis de uma consulta agendada."""

    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
