"""Roteador de prescrições (/prescriptions)."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from hospital.core.audit import record_access
from hospital.core.deps import (
    CurrentUser,
    CurrentUserDep,
    PrescriptionServiceDep,
    require_role,
)
from hospital.domain.enums import UserRole
from hospital.schemas.prescription import PrescriptionCreate, PrescriptionResponse

router = APIRouter(prefix="/prescriptions", tags=["prescriptions"])

# Prescrever é ato médico: apenas profissionais ou administradores.
_WRITER = require_role(UserRole.ADMIN, UserRole.PRACTITIONER)


@router.post("", response_model=PrescriptionResponse, status_code=status.HTTP_201_CREATED)
async def create_prescription(
    payload: PrescriptionCreate,
    service: PrescriptionServiceDep,
    user: Annotated[CurrentUser, Depends(_WRITER)],
) -> PrescriptionResponse:
    """Criar uma prescrição; interação conhecida retorna HTTP 409.

    Envie ``override_interactions=true`` para prescrever ciente do alerta.
    """
    prescription = await service.create(
        patient_id=payload.patient_id,
        practitioner_id=payload.practitioner_id,
        medications=payload.medications,
        notes=payload.notes,
        override_interactions=payload.override_interactions,
    )
    record_access(
        actor=user.username,
        action="create",
        resource="prescription",
        resource_id=prescription.id,
        subject=payload.patient_id,
    )
    return PrescriptionResponse.from_entity(prescription)


@router.get("/patient/{patient_id}", response_model=list[PrescriptionResponse])
async def list_patient_prescriptions(
    patient_id: str, service: PrescriptionServiceDep, _: CurrentUserDep
) -> list[PrescriptionResponse]:
    """Listar as prescrições de um paciente."""
    prescriptions = await service.list_for_patient(patient_id)
    return [PrescriptionResponse.from_entity(item) for item in prescriptions]
