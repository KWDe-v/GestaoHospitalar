"""Interfaces de repositório (contratos independentes de infraestrutura)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, TypeVar, runtime_checkable

from hospital.domain.entities import (
    Appointment,
    Entity,
    MedicalRecord,
    Patient,
    Practitioner,
    Prescription,
    User,
)

T = TypeVar("T", bound=Entity)


@runtime_checkable
class Repository(Protocol[T]):
    """Contrato CRUD genérico para um agregado.

    A ordenação e a semântica de igualdade são por ``id``. Implementações
    devem persistir cópias independentes para evitar aliasing acidental.
    """

    async def add(self, entity: T) -> T:
        """Persistir uma nova entidade e devolvê-la."""
        ...

    async def get(self, entity_id: str) -> T | None:
        """Recuperar por ``id`` ou ``None`` se ausente."""
        ...

    async def list_all(self) -> list[T]:
        """Listar todas as entidades da coleção."""
        ...

    async def update(self, entity: T) -> T:
        """Substituir a entidade existente de mesmo ``id``."""
        ...

    async def delete(self, entity_id: str) -> bool:
        """Remover por ``id``; ``True`` se algo foi removido."""
        ...


class UserRepository(Repository[User], Protocol):
    """Repositório de usuários com busca por ``username``."""

    async def get_by_username(self, username: str) -> User | None:
        """Recuperar usuário pelo nome de login (único)."""
        ...


class PatientRepository(Repository[Patient], Protocol):
    """Repositório de pacientes."""


class PractitionerRepository(Repository[Practitioner], Protocol):
    """Repositório de profissionais de saúde."""


class AppointmentRepository(Repository[Appointment], Protocol):
    """Repositório de consultas com consultas auxiliares por agente."""

    async def list_by_practitioner(self, practitioner_id: str) -> list[Appointment]:
        """Todas as consultas de um profissional (para detectar conflito)."""
        ...

    async def list_by_patient(self, patient_id: str) -> list[Appointment]:
        """Todas as consultas de um paciente."""
        ...


class MedicalRecordRepository(Repository[MedicalRecord], Protocol):
    """Repositório de versões de prontuário."""

    async def list_by_patient(self, patient_id: str) -> list[MedicalRecord]:
        """Versões do prontuário de um paciente, ordenadas por ``version``."""
        ...


class PrescriptionRepository(Repository[Prescription], Protocol):
    """Repositório de prescrições."""

    async def list_by_patient(self, patient_id: str) -> list[Prescription]:
        """Todas as prescrições de um paciente."""
        ...


@dataclass(slots=True)
class Repositories:
    """Contêiner de injeção com todos os repositórios da aplicação."""

    users: UserRepository
    patients: PatientRepository
    practitioners: PractitionerRepository
    appointments: AppointmentRepository
    records: MedicalRecordRepository
    prescriptions: PrescriptionRepository
