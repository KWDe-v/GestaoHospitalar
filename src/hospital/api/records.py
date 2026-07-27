"""Roteador de prontuário eletrônico versionado (/records)."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from hospital.core.audit import record_access
from hospital.core.deps import CurrentUser, CurrentUserDep, RecordServiceDep, require_role
from hospital.domain.enums import UserRole
from hospital.schemas.record import RecordCreate, RecordResponse

router = APIRouter(prefix="/records", tags=["records"])

# Prontuário só pode ser escrito por profissionais de saúde ou administradores.
_WRITER = require_role(UserRole.ADMIN, UserRole.PRACTITIONER)


@router.post(
    "/{patient_id}/versions",
    response_model=RecordResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_record_version(
    patient_id: str,
    payload: RecordCreate,
    service: RecordServiceDep,
    user: Annotated[CurrentUser, Depends(_WRITER)],
) -> RecordResponse:
    """Criar uma nova versão do prontuário, preservando as anteriores."""
    record = await service.add_version(
        patient_id=patient_id, content=payload.content, author_id=user.username
    )
    record_access(
        actor=user.username,
        action="create_version",
        resource="medical_record",
        resource_id=record.id,
        subject=patient_id,
    )
    return RecordResponse.from_entity(record)


@router.get("/{patient_id}/versions", response_model=list[RecordResponse])
async def list_record_versions(
    patient_id: str, service: RecordServiceDep, user: CurrentUserDep
) -> list[RecordResponse]:
    """Listar todas as versões do prontuário de um paciente."""
    versions = await service.list_versions(patient_id)
    record_access(
        actor=user.username,
        action="read_versions",
        resource="medical_record",
        resource_id=patient_id,
        subject=patient_id,
    )
    return [RecordResponse.from_entity(record) for record in versions]


@router.get("/{patient_id}/latest", response_model=RecordResponse)
async def latest_record(
    patient_id: str, service: RecordServiceDep, user: CurrentUserDep
) -> RecordResponse:
    """Recuperar a versão mais recente do prontuário."""
    record = await service.latest(patient_id)
    record_access(
        actor=user.username,
        action="read_latest",
        resource="medical_record",
        resource_id=record.id,
        subject=patient_id,
    )
    return RecordResponse.from_entity(record)
