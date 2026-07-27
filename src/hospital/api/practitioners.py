"""Roteador de profissionais (/practitioners)."""
from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from hospital.core.deps import (
    CurrentUser,
    CurrentUserDep,
    PractitionerServiceDep,
    require_role,
)
from hospital.domain.enums import UserRole
from hospital.schemas.practitioner import PractitionerCreate, PractitionerResponse

router = APIRouter(prefix="/practitioners", tags=["practitioners"])

_WRITER = require_role(UserRole.ADMIN, UserRole.STAFF)


@router.post("", response_model=PractitionerResponse, status_code=status.HTTP_201_CREATED)
async def create_practitioner(
    payload: PractitionerCreate,
    service: PractitionerServiceDep,
    _: Annotated[CurrentUser, Depends(_WRITER)],
) -> PractitionerResponse:
    """Cadastrar um profissional de saúde."""
    practitioner = await service.create(
        full_name=payload.full_name,
        specialty=payload.specialty,
        registration=payload.registration,
    )
    return PractitionerResponse.from_entity(practitioner)


@router.get("", response_model=list[PractitionerResponse])
async def list_practitioners(
    service: PractitionerServiceDep, _: CurrentUserDep
) -> list[PractitionerResponse]:
    """Listar todos os profissionais."""
    practitioners = await service.list_all()
    return [PractitionerResponse.from_entity(item) for item in practitioners]


@router.get("/{practitioner_id}", response_model=PractitionerResponse)
async def get_practitioner(
    practitioner_id: str, service: PractitionerServiceDep, _: CurrentUserDep
) -> PractitionerResponse:
    """Recuperar um profissional por identificador."""
    practitioner = await service.get(practitioner_id)
    return PractitionerResponse.from_entity(practitioner)
