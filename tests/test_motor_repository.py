"""Testes da implementação MotorRepository usando mongomock-motor.

Exercita a serialização entidade <-> documento sem exigir um MongoDB real.
Se ``mongomock-motor`` não estiver instalado, o módulo é ignorado.
"""
from __future__ import annotations

from datetime import date

import pytest

mongomock_motor = pytest.importorskip("mongomock_motor")

from hospital.domain.entities import MedicalRecord, Patient  # noqa: E402
from hospital.domain.enums import Sex  # noqa: E402
from hospital.repositories.motor import (  # noqa: E402
    MotorMedicalRecordRepository,
    MotorPatientRepository,
)


def _database() -> object:
    return mongomock_motor.AsyncMongoMockClient()["hospital_test"]


async def test_motor_patient_roundtrip() -> None:
    db = _database()
    repo = MotorPatientRepository(db["patients"])
    patient = Patient(
        full_name="Bianca", birth_date=date(1988, 4, 4), sex=Sex.FEMALE, height_m=1.6,
        weight_kg=60.0,
    )
    await repo.add(patient)

    fetched = await repo.get(patient.id)
    assert fetched is not None
    assert fetched.full_name == "Bianca"
    assert fetched.bmi() == round(60.0 / (1.6**2), 1)

    all_patients = await repo.list_all()
    assert len(all_patients) == 1


async def test_motor_records_sorted_by_version() -> None:
    db = _database()
    repo = MotorMedicalRecordRepository(db["records"])
    for version in (3, 1, 2):
        await repo.add(
            MedicalRecord(
                patient_id="p1", version=version, content=f"v{version}", author_id="a"
            )
        )
    versions = await repo.list_by_patient("p1")
    assert [record.version for record in versions] == [1, 2, 3]
