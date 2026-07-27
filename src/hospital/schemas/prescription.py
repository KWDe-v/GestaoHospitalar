"""Esquemas de prescrição."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from hospital.domain.entities import Prescription


class PrescriptionCreate(BaseModel):
    """Dados de entrada para criar uma prescrição."""

    patient_id: str = Field(min_length=1)
    practitioner_id: str = Field(min_length=1)
    medications: list[str] = Field(min_length=1)
    notes: str | None = None
    override_interactions: bool = False


class PrescriptionResponse(BaseModel):
    """Representação de saída de uma prescrição."""

    id: str
    patient_id: str
    practitioner_id: str
    medications: list[str]
    notes: str | None
    created_at: datetime

    @classmethod
    def from_entity(cls, prescription: Prescription) -> PrescriptionResponse:
        """Construir a resposta a partir da entidade de domínio."""
        return cls(
            id=prescription.id,
            patient_id=prescription.patient_id,
            practitioner_id=prescription.practitioner_id,
            medications=prescription.medications,
            notes=prescription.notes,
            created_at=prescription.created_at,
        )
