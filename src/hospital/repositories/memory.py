"""Implementações in-memory dos repositórios (testes e execução sem Mongo)."""
from __future__ import annotations

from hospital.domain.entities import (
    Appointment,
    Entity,
    MedicalRecord,
    Patient,
    Practitioner,
    Prescription,
    User,
)
from hospital.repositories.base import Repositories


class InMemoryRepository[T: Entity]:
    """Repositório genérico baseado em dicionário, seguro para testes.

    Armazena cópias profundas (via ``model_copy(deep=True)``) para que
    mutações externas não vazem para o estado persistido, imitando o
    isolamento de uma base real.
    """

    def __init__(self) -> None:
        self._items: dict[str, T] = {}

    async def add(self, entity: T) -> T:
        self._items[entity.id] = entity.model_copy(deep=True)
        return entity.model_copy(deep=True)

    async def get(self, entity_id: str) -> T | None:
        found = self._items.get(entity_id)
        return found.model_copy(deep=True) if found is not None else None

    async def list_all(self) -> list[T]:
        return [item.model_copy(deep=True) for item in self._items.values()]

    async def update(self, entity: T) -> T:
        self._items[entity.id] = entity.model_copy(deep=True)
        return entity.model_copy(deep=True)

    async def delete(self, entity_id: str) -> bool:
        return self._items.pop(entity_id, None) is not None


class InMemoryUserRepository(InMemoryRepository[User]):
    """Usuários em memória com busca por ``username``."""

    async def get_by_username(self, username: str) -> User | None:
        for item in self._items.values():
            if item.username == username:
                return item.model_copy(deep=True)
        return None


class InMemoryPatientRepository(InMemoryRepository[Patient]):
    """Pacientes em memória."""


class InMemoryPractitionerRepository(InMemoryRepository[Practitioner]):
    """Profissionais em memória."""


class InMemoryAppointmentRepository(InMemoryRepository[Appointment]):
    """Consultas em memória com filtros por profissional e paciente."""

    async def list_by_practitioner(self, practitioner_id: str) -> list[Appointment]:
        return [
            item.model_copy(deep=True)
            for item in self._items.values()
            if item.practitioner_id == practitioner_id
        ]

    async def list_by_patient(self, patient_id: str) -> list[Appointment]:
        return [
            item.model_copy(deep=True)
            for item in self._items.values()
            if item.patient_id == patient_id
        ]


class InMemoryMedicalRecordRepository(InMemoryRepository[MedicalRecord]):
    """Versões de prontuário em memória, ordenadas por ``version``."""

    async def list_by_patient(self, patient_id: str) -> list[MedicalRecord]:
        versions = [
            item.model_copy(deep=True)
            for item in self._items.values()
            if item.patient_id == patient_id
        ]
        return sorted(versions, key=lambda record: record.version)


class InMemoryPrescriptionRepository(InMemoryRepository[Prescription]):
    """Prescrições em memória."""

    async def list_by_patient(self, patient_id: str) -> list[Prescription]:
        return [
            item.model_copy(deep=True)
            for item in self._items.values()
            if item.patient_id == patient_id
        ]


def build_memory_repositories() -> Repositories:
    """Montar um contêiner de repositórios totalmente in-memory."""
    return Repositories(
        users=InMemoryUserRepository(),
        patients=InMemoryPatientRepository(),
        practitioners=InMemoryPractitionerRepository(),
        appointments=InMemoryAppointmentRepository(),
        records=InMemoryMedicalRecordRepository(),
        prescriptions=InMemoryPrescriptionRepository(),
    )
