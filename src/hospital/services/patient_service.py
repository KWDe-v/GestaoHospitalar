"""Serviço de pacientes."""
from __future__ import annotations

from datetime import date

from hospital.domain.entities import Patient
from hospital.domain.enums import Sex
from hospital.domain.errors import EntityNotFoundError
from hospital.repositories.base import PatientRepository


class PatientService:
    """Casos de uso de cadastro e consulta de pacientes."""

    def __init__(self, patients: PatientRepository) -> None:
        self._patients = patients

    async def create(
        self,
        *,
        full_name: str,
        birth_date: date,
        sex: Sex,
        height_m: float | None = None,
        weight_kg: float | None = None,
        document: str | None = None,
    ) -> Patient:
        """Cadastrar um novo paciente."""
        patient = Patient(
            full_name=full_name,
            birth_date=birth_date,
            sex=sex,
            height_m=height_m,
            weight_kg=weight_kg,
            document=document,
        )
        return await self._patients.add(patient)

    async def get(self, patient_id: str) -> Patient:
        """Recuperar um paciente ou levantar :class:`EntityNotFoundError`."""
        patient = await self._patients.get(patient_id)
        if patient is None:
            raise EntityNotFoundError("Paciente", patient_id)
        return patient

    async def list_all(self) -> list[Patient]:
        """Listar todos os pacientes."""
        return await self._patients.list_all()

    async def update(
        self,
        patient_id: str,
        *,
        full_name: str | None = None,
        height_m: float | None = None,
        weight_kg: float | None = None,
        document: str | None = None,
    ) -> Patient:
        """Atualizar campos mutáveis do paciente."""
        patient = await self.get(patient_id)
        updated = patient.model_copy(
            update={
                key: value
                for key, value in {
                    "full_name": full_name,
                    "height_m": height_m,
                    "weight_kg": weight_kg,
                    "document": document,
                }.items()
                if value is not None
            }
        )
        return await self._patients.update(updated)

    async def delete(self, patient_id: str) -> None:
        """Remover um paciente; erro se inexistente."""
        if not await self._patients.delete(patient_id):
            raise EntityNotFoundError("Paciente", patient_id)
