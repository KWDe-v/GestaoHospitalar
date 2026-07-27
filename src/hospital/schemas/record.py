"""Esquemas de prontuário eletrônico versionado."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from hospital.domain.entities import MedicalRecord


class RecordCreate(BaseModel):
    """Conteúdo de uma nova versão de prontuário."""

    content: str = Field(min_length=1)


class RecordResponse(BaseModel):
    """Representação de uma versão de prontuário."""

    id: str
    patient_id: str
    version: int
    content: str
    author_id: str
    created_at: datetime

    @classmethod
    def from_entity(cls, record: MedicalRecord) -> RecordResponse:
        """Construir a resposta a partir da entidade de domínio."""
        return cls(
            id=record.id,
            patient_id=record.patient_id,
            version=record.version,
            content=record.content,
            author_id=record.author_id,
            created_at=record.created_at,
        )
