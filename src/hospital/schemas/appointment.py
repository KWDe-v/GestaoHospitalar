"""Esquemas de consulta / agendamento."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from hospital.domain.entities import Appointment
from hospital.domain.enums import AppointmentStatus


class AppointmentCreate(BaseModel):
    """Dados de entrada para agendar uma consulta."""

    patient_id: str = Field(min_length=1)
    practitioner_id: str = Field(min_length=1)
    start: datetime
    end: datetime
    reason: str | None = None


class AppointmentResponse(BaseModel):
    """Representação de saída de uma consulta."""

    id: str
    patient_id: str
    practitioner_id: str
    start: datetime
    end: datetime
    reason: str | None
    status: AppointmentStatus

    @classmethod
    def from_entity(cls, appointment: Appointment) -> AppointmentResponse:
        """Construir a resposta a partir da entidade de domínio."""
        return cls(
            id=appointment.id,
            patient_id=appointment.patient_id,
            practitioner_id=appointment.practitioner_id,
            start=appointment.start,
            end=appointment.end,
            reason=appointment.reason,
            status=AppointmentStatus(appointment.status),
        )
