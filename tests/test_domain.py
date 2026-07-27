"""Testes unitários puros do domínio (sem I/O nem framework web)."""
from __future__ import annotations

from datetime import date

from hospital.domain.entities import Patient
from hospital.domain.enums import Sex
from hospital.services.interactions import find_interactions


def test_patient_age_and_bmi() -> None:
    patient = Patient(
        full_name="Ana Souza",
        birth_date=date(2000, 1, 1),
        sex=Sex.FEMALE,
        height_m=2.0,
        weight_kg=80.0,
    )
    assert patient.age(date(2026, 1, 1)) == 26
    assert patient.bmi() == 20.0


def test_patient_bmi_none_without_measures() -> None:
    patient = Patient(full_name="Sem Medidas", birth_date=date(1990, 5, 5), sex=Sex.MALE)
    assert patient.bmi() is None


def test_find_interactions_detects_known_pair() -> None:
    conflicts = find_interactions(["Warfarin", "aspirin", "paracetamol"])
    assert len(conflicts) == 1
    assert {name.lower() for name in conflicts[0]} == {"warfarin", "aspirin"}


def test_find_interactions_empty_when_safe() -> None:
    assert find_interactions(["paracetamol", "amoxicillin"]) == []
