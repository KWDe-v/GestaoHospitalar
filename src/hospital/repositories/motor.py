"""Implementações de repositório sobre MongoDB (driver *motor*).

As entidades são serializadas com ``model_dump(mode="json")`` e o campo ``id``
é mapeado para ``_id`` da coleção. Assim datas/instantes viram strings ISO
determinísticas, evitando divergências de fuso e mantendo compatibilidade
tanto com o MongoDB real quanto com ``mongomock-motor`` nos testes.
"""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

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

if TYPE_CHECKING:  # pragma: no cover - apenas para tipagem estática
    from motor.motor_asyncio import AsyncIOMotorCollection, AsyncIOMotorDatabase

    Collection = AsyncIOMotorCollection[dict[str, Any]]
    Database = AsyncIOMotorDatabase[dict[str, Any]]


class MotorRepository[T: Entity]:
    """Repositório genérico assíncrono para uma coleção do MongoDB."""

    def __init__(self, collection: Collection, model: type[T]) -> None:
        self._collection = collection
        self._model = model

    def _to_document(self, entity: T) -> dict[str, Any]:
        document = entity.model_dump(mode="json")
        document["_id"] = document.pop("id")
        return document

    def _to_entity(self, document: dict[str, Any]) -> T:
        data = dict(document)
        data["id"] = data.pop("_id")
        return self._model.model_validate(data)

    async def add(self, entity: T) -> T:
        await self._collection.insert_one(self._to_document(entity))
        return entity

    async def get(self, entity_id: str) -> T | None:
        document = await self._collection.find_one({"_id": entity_id})
        return self._to_entity(document) if document is not None else None

    async def list_all(self) -> list[T]:
        cursor = self._collection.find({})
        return [self._to_entity(doc) async for doc in cursor]

    async def update(self, entity: T) -> T:
        await self._collection.replace_one(
            {"_id": entity.id}, self._to_document(entity), upsert=True
        )
        return entity

    async def delete(self, entity_id: str) -> bool:
        result = await self._collection.delete_one({"_id": entity_id})
        return bool(result.deleted_count)

    async def _find(self, query: dict[str, Any]) -> list[T]:
        cursor = self._collection.find(query)
        return [self._to_entity(doc) async for doc in cursor]


class MotorUserRepository(MotorRepository[User]):
    """Usuários no MongoDB."""

    def __init__(self, collection: Collection) -> None:
        super().__init__(collection, User)

    async def get_by_username(self, username: str) -> User | None:
        document = await self._collection.find_one({"username": username})
        return self._to_entity(document) if document is not None else None


class MotorPatientRepository(MotorRepository[Patient]):
    """Pacientes no MongoDB."""

    def __init__(self, collection: Collection) -> None:
        super().__init__(collection, Patient)


class MotorPractitionerRepository(MotorRepository[Practitioner]):
    """Profissionais no MongoDB."""

    def __init__(self, collection: Collection) -> None:
        super().__init__(collection, Practitioner)


class MotorAppointmentRepository(MotorRepository[Appointment]):
    """Consultas no MongoDB."""

    def __init__(self, collection: Collection) -> None:
        super().__init__(collection, Appointment)

    async def list_by_practitioner(self, practitioner_id: str) -> list[Appointment]:
        return await self._find({"practitioner_id": practitioner_id})

    async def list_by_patient(self, patient_id: str) -> list[Appointment]:
        return await self._find({"patient_id": patient_id})


class MotorMedicalRecordRepository(MotorRepository[MedicalRecord]):
    """Versões de prontuário no MongoDB."""

    def __init__(self, collection: Collection) -> None:
        super().__init__(collection, MedicalRecord)

    async def list_by_patient(self, patient_id: str) -> list[MedicalRecord]:
        versions = await self._find({"patient_id": patient_id})
        return sorted(versions, key=lambda record: record.version)


class MotorPrescriptionRepository(MotorRepository[Prescription]):
    """Prescrições no MongoDB."""

    def __init__(self, collection: Collection) -> None:
        super().__init__(collection, Prescription)

    async def list_by_patient(self, patient_id: str) -> list[Prescription]:
        return await self._find({"patient_id": patient_id})


def build_motor_repositories(database: Database) -> Repositories:
    """Montar o contêiner de repositórios ligados a um banco *motor*."""
    return Repositories(
        users=MotorUserRepository(database["users"]),
        patients=MotorPatientRepository(database["patients"]),
        practitioners=MotorPractitionerRepository(database["practitioners"]),
        appointments=MotorAppointmentRepository(database["appointments"]),
        records=MotorMedicalRecordRepository(database["records"]),
        prescriptions=MotorPrescriptionRepository(database["prescriptions"]),
    )
