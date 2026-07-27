"""Testes da implementação in-memory dos repositórios."""
from __future__ import annotations

from datetime import date

from hospital.domain.entities import MedicalRecord, Patient
from hospital.domain.enums import Sex
from hospital.repositories.memory import (
    InMemoryMedicalRecordRepository,
    InMemoryPatientRepository,
)


async def test_crud_roundtrip() -> None:
    repo = InMemoryPatientRepository()
    patient = Patient(full_name="João", birth_date=date(1980, 3, 3), sex=Sex.MALE)
    await repo.add(patient)

    fetched = await repo.get(patient.id)
    assert fetched is not None
    assert fetched.full_name == "João"

    updated = patient.model_copy(update={"full_name": "João Silva"})
    await repo.update(updated)
    again = await repo.get(patient.id)
    assert again is not None and again.full_name == "João Silva"

    assert await repo.delete(patient.id) is True
    assert await repo.get(patient.id) is None


async def test_stored_copies_are_isolated() -> None:
    repo = InMemoryPatientRepository()
    patient = Patient(full_name="Isolada", birth_date=date(1999, 9, 9), sex=Sex.FEMALE)
    await repo.add(patient)
    patient.full_name = "Mutada fora do repo"
    stored = await repo.get(patient.id)
    assert stored is not None and stored.full_name == "Isolada"


async def test_records_sorted_by_version() -> None:
    repo = InMemoryMedicalRecordRepository()
    for version in (2, 1, 3):
        await repo.add(
            MedicalRecord(
                patient_id="p1", version=version, content=f"v{version}", author_id="a"
            )
        )
    versions = await repo.list_by_patient("p1")
    assert [record.version for record in versions] == [1, 2, 3]
