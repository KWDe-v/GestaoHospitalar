"""Esquemas de profissional de saúde."""
from __future__ import annotations

from pydantic import BaseModel, Field

from hospital.domain.entities import Practitioner


class PractitionerCreate(BaseModel):
    """Dados de entrada para cadastrar um profissional."""

    full_name: str = Field(min_length=1)
    specialty: str = Field(min_length=1)
    registration: str = Field(min_length=1)


class PractitionerResponse(BaseModel):
    """Representação de saída de um profissional."""

    id: str
    full_name: str
    specialty: str
    registration: str

    @classmethod
    def from_entity(cls, practitioner: Practitioner) -> PractitionerResponse:
        """Construir a resposta a partir da entidade de domínio."""
        return cls(
            id=practitioner.id,
            full_name=practitioner.full_name,
            specialty=practitioner.specialty,
            registration=practitioner.registration,
        )
