"""Esquemas de paciente."""
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field

from hospital.domain.entities import Patient
from hospital.domain.enums import Sex


class PatientCreate(BaseModel):
    """Dados de entrada para cadastrar um paciente."""

    full_name: str = Field(min_length=1)
    birth_date: date
    sex: Sex
    height_m: float | None = Field(default=None, gt=0, le=3.0)
    weight_kg: float | None = Field(default=None, gt=0, le=650.0)
    document: str | None = None


class PatientUpdate(BaseModel):
    """Campos mutáveis de um paciente (todos opcionais)."""

    full_name: str | None = Field(default=None, min_length=1)
    height_m: float | None = Field(default=None, gt=0, le=3.0)
    weight_kg: float | None = Field(default=None, gt=0, le=650.0)
    document: str | None = None


class PatientResponse(BaseModel):
    """Representação de saída com idade e IMC calculados."""

    id: str
    full_name: str
    birth_date: date
    sex: Sex
    height_m: float | None
    weight_kg: float | None
    document: str | None
    age: int
    bmi: float | None

    @classmethod
    def from_entity(cls, patient: Patient) -> PatientResponse:
        """Construir a resposta derivando idade e IMC do domínio."""
        return cls(
            id=patient.id,
            full_name=patient.full_name,
            birth_date=patient.birth_date,
            sex=Sex(patient.sex),
            height_m=patient.height_m,
            weight_kg=patient.weight_kg,
            document=patient.document,
            age=patient.age(),
            bmi=patient.bmi(),
        )
