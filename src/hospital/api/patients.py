"""Roteador de pacientes (/patients)."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from hospital.core.audit import record_access
from hospital.core.deps import CurrentUser, CurrentUserDep, PatientServiceDep, require_role
from hospital.domain.enums import UserRole
from hospital.schemas.patient import PatientCreate, PatientResponse, PatientUpdate

router = APIRouter(prefix="/patients", tags=["patients"])

_WRITER = require_role(UserRole.ADMIN, UserRole.STAFF, UserRole.PRACTITIONER)


@router.post("", response_model=PatientResponse, status_code=status.HTTP_201_CREATED)
async def create_patient(
    payload: PatientCreate,
    service: PatientServiceDep,
    user: Annotated[CurrentUser, Depends(_WRITER)],
) -> PatientResponse:
    """Cadastrar um paciente; idade e IMC são calculados na resposta."""
    patient = await service.create(
        full_name=payload.full_name,
        birth_date=payload.birth_date,
        sex=payload.sex,
        height_m=payload.height_m,
        weight_kg=payload.weight_kg,
        document=payload.document,
    )
    record_access(
        actor=user.username,
        action="create",
        resource="patient",
        resource_id=patient.id,
        subject=patient.document,
    )
    return PatientResponse.from_entity(patient)


@router.get("", response_model=list[PatientResponse])
async def list_patients(
    service: PatientServiceDep, _: CurrentUserDep
) -> list[PatientResponse]:
    """Listar todos os pacientes."""
    patients = await service.list_all()
    return [PatientResponse.from_entity(patient) for patient in patients]


@router.get("/{patient_id}", response_model=PatientResponse)
async def get_patient(
    patient_id: str, service: PatientServiceDep, user: CurrentUserDep
) -> PatientResponse:
    """Recuperar um paciente por identificador."""
    patient = await service.get(patient_id)
    record_access(
        actor=user.username,
        action="read",
        resource="patient",
        resource_id=patient.id,
        subject=patient.document,
    )
    return PatientResponse.from_entity(patient)


@router.patch("/{patient_id}", response_model=PatientResponse)
async def update_patient(
    patient_id: str,
    payload: PatientUpdate,
    service: PatientServiceDep,
    user: Annotated[CurrentUser, Depends(_WRITER)],
) -> PatientResponse:
    """Atualizar campos mutáveis de um paciente."""
    patient = await service.update(
        patient_id,
        full_name=payload.full_name,
        height_m=payload.height_m,
        weight_kg=payload.weight_kg,
        document=payload.document,
    )
    record_access(
        actor=user.username,
        action="update",
        resource="patient",
        resource_id=patient.id,
        subject=patient.document,
    )
    return PatientResponse.from_entity(patient)


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_patient(
    patient_id: str,
    service: PatientServiceDep,
    user: Annotated[CurrentUser, Depends(require_role(UserRole.ADMIN))],
) -> None:
    """Remover um paciente (exclusivo de administradores)."""
    await service.delete(patient_id)
    record_access(
        actor=user.username, action="delete", resource="patient", resource_id=patient_id
    )
