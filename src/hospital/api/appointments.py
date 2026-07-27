"""Roteador de consultas (/appointments)."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from hospital.core.deps import (
    AppointmentServiceDep,
    CurrentUser,
    CurrentUserDep,
    require_role,
)
from hospital.domain.enums import UserRole
from hospital.schemas.appointment import AppointmentCreate, AppointmentResponse

router = APIRouter(prefix="/appointments", tags=["appointments"])

_WRITER = require_role(UserRole.ADMIN, UserRole.STAFF, UserRole.PRACTITIONER)


@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
async def schedule_appointment(
    payload: AppointmentCreate,
    service: AppointmentServiceDep,
    _: Annotated[CurrentUser, Depends(_WRITER)],
) -> AppointmentResponse:
    """Agendar uma consulta; conflito de horário retorna HTTP 409."""
    appointment = await service.schedule(
        patient_id=payload.patient_id,
        practitioner_id=payload.practitioner_id,
        start=payload.start,
        end=payload.end,
        reason=payload.reason,
    )
    return AppointmentResponse.from_entity(appointment)


@router.get("", response_model=list[AppointmentResponse])
async def list_appointments(
    service: AppointmentServiceDep, _: CurrentUserDep
) -> list[AppointmentResponse]:
    """Listar todas as consultas."""
    appointments = await service.list_all()
    return [AppointmentResponse.from_entity(item) for item in appointments]


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: str, service: AppointmentServiceDep, _: CurrentUserDep
) -> AppointmentResponse:
    """Recuperar uma consulta por identificador."""
    appointment = await service.get(appointment_id)
    return AppointmentResponse.from_entity(appointment)


@router.post("/{appointment_id}/cancel", response_model=AppointmentResponse)
async def cancel_appointment(
    appointment_id: str,
    service: AppointmentServiceDep,
    _: Annotated[CurrentUser, Depends(_WRITER)],
) -> AppointmentResponse:
    """Cancelar uma consulta, liberando o horário do profissional."""
    appointment = await service.cancel(appointment_id)
    return AppointmentResponse.from_entity(appointment)
