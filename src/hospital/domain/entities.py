"""Entidades e agregados do domínio hospitalar.

As entidades usam Pydantic v2 como estrutura de dados tipada e serializável,
mas não contêm nenhuma dependência de framework web ou de persistência: são
o núcleo puro do sistema. Cálculos clínicos ficam em :mod:`hospital.clinical`.
"""
from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from hospital.clinical import age_years, bmi
from hospital.domain.enums import AppointmentStatus, Sex, UserRole


def _new_id() -> str:
    """Gerar um identificador único (UUID4) como string."""
    return str(uuid4())


def _now() -> datetime:
    """Instante atual em UTC (timezone-aware)."""
    return datetime.now(UTC)


class Entity(BaseModel):
    """Raiz comum: identidade estável e configuração de serialização."""

    model_config = ConfigDict(use_enum_values=True)

    id: str = Field(default_factory=_new_id)


class User(Entity):
    """Usuário autenticável da API."""

    username: str
    password_hash: str
    role: UserRole = UserRole.STAFF
    created_at: datetime = Field(default_factory=_now)


class Patient(Entity):
    """Paciente cadastrado no hospital."""

    full_name: str
    birth_date: date
    sex: Sex
    height_m: float | None = None
    weight_kg: float | None = None
    document: str | None = None
    created_at: datetime = Field(default_factory=_now)

    def age(self, today: date | None = None) -> int:
        """Idade em anos completos, delegando a :func:`clinical.age_years`."""
        return age_years(self.birth_date, today or date.today())

    def bmi(self) -> float | None:
        """IMC quando altura e peso estão disponíveis (:func:`clinical.bmi`)."""
        if self.height_m is None or self.weight_kg is None:
            return None
        return bmi(self.weight_kg, self.height_m)


class Practitioner(Entity):
    """Profissional de saúde (médico, enfermeiro etc.)."""

    full_name: str
    specialty: str
    registration: str
    created_at: datetime = Field(default_factory=_now)


class Appointment(Entity):
    """Consulta agendada entre paciente e profissional.

    ``start`` e ``end`` são instantes; a detecção de conflito usa os valores
    em minutos epoch com :func:`clinical.overlaps`.
    """

    patient_id: str
    practitioner_id: str
    start: datetime
    end: datetime
    reason: str | None = None
    status: AppointmentStatus = AppointmentStatus.SCHEDULED
    created_at: datetime = Field(default_factory=_now)


class MedicalRecord(Entity):
    """Uma versão imutável do prontuário de um paciente.

    Cada atualização cria uma nova instância com ``version`` incrementado,
    preservando integralmente as versões anteriores (nunca sobrescreve).
    """

    patient_id: str
    version: int
    content: str
    author_id: str
    created_at: datetime = Field(default_factory=_now)


class Prescription(Entity):
    """Prescrição de medicamentos para um paciente."""

    patient_id: str
    practitioner_id: str
    medications: list[str]
    notes: str | None = None
    created_at: datetime = Field(default_factory=_now)
