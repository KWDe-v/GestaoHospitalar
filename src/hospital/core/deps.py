"""Injeção de dependências da API (repositórios, serviços e segurança)."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from hospital.config import Settings, get_settings
from hospital.core.security import decode_access_token
from hospital.domain.enums import UserRole
from hospital.domain.errors import AuthenticationError, AuthorizationError
from hospital.repositories.base import Repositories
from hospital.services.appointment_service import AppointmentService
from hospital.services.auth_service import AuthService
from hospital.services.patient_service import PatientService
from hospital.services.practitioner_service import PractitionerService
from hospital.services.prescription_service import PrescriptionService
from hospital.services.record_service import MedicalRecordService

_bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True, slots=True)
class CurrentUser:
    """Identidade autenticada extraída de um token JWT válido."""

    username: str
    role: UserRole


def get_repositories(request: Request) -> Repositories:
    """Recuperar o contêiner de repositórios do estado da aplicação."""
    repositories: Repositories = request.app.state.repositories
    return repositories


SettingsDep = Annotated[Settings, Depends(get_settings)]
RepositoriesDep = Annotated[Repositories, Depends(get_repositories)]


def get_auth_service(repositories: RepositoriesDep, settings: SettingsDep) -> AuthService:
    """Construir o serviço de autenticação."""
    return AuthService(repositories.users, settings)


def get_patient_service(repositories: RepositoriesDep) -> PatientService:
    """Construir o serviço de pacientes."""
    return PatientService(repositories.patients)


def get_practitioner_service(repositories: RepositoriesDep) -> PractitionerService:
    """Construir o serviço de profissionais."""
    return PractitionerService(repositories.practitioners)


def get_appointment_service(repositories: RepositoriesDep) -> AppointmentService:
    """Construir o serviço de agendamento."""
    return AppointmentService(
        repositories.appointments, repositories.patients, repositories.practitioners
    )


def get_record_service(repositories: RepositoriesDep) -> MedicalRecordService:
    """Construir o serviço de prontuário."""
    return MedicalRecordService(repositories.records, repositories.patients)


def get_prescription_service(repositories: RepositoriesDep) -> PrescriptionService:
    """Construir o serviço de prescrições."""
    return PrescriptionService(
        repositories.prescriptions, repositories.patients, repositories.practitioners
    )


def get_current_user(
    settings: SettingsDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> CurrentUser:
    """Validar o token Bearer e devolver a identidade autenticada."""
    if credentials is None:
        raise AuthenticationError("Credenciais de autenticação ausentes")
    payload = decode_access_token(credentials.credentials, settings)
    username = payload.get("sub")
    role = payload.get("role")
    if not isinstance(username, str) or not isinstance(role, str):
        raise AuthenticationError("Token com formato inválido")
    return CurrentUser(username=username, role=UserRole(role))


def require_role(*roles: UserRole) -> Callable[[CurrentUser], CurrentUser]:
    """Criar uma dependência que exige um dos papéis informados."""

    def dependency(
        user: Annotated[CurrentUser, Depends(get_current_user)],
    ) -> CurrentUser:
        if user.role not in roles:
            raise AuthorizationError(
                f"Papel '{user.role}' sem permissão para esta operação"
            )
        return user

    return dependency


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
PatientServiceDep = Annotated[PatientService, Depends(get_patient_service)]
PractitionerServiceDep = Annotated[PractitionerService, Depends(get_practitioner_service)]
AppointmentServiceDep = Annotated[AppointmentService, Depends(get_appointment_service)]
RecordServiceDep = Annotated[MedicalRecordService, Depends(get_record_service)]
PrescriptionServiceDep = Annotated[PrescriptionService, Depends(get_prescription_service)]
CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]
