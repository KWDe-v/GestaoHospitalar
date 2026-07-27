"""Serviço de prescrições com verificação de interação medicamentosa."""
from __future__ import annotations

from hospital.domain.entities import Prescription
from hospital.domain.errors import DrugInteractionError, EntityNotFoundError
from hospital.repositories.base import (
    PatientRepository,
    PractitionerRepository,
    PrescriptionRepository,
)
from hospital.services.interactions import find_interactions


class PrescriptionService:
    """Casos de uso de prescrição, com alerta de interação medicamentosa."""

    def __init__(
        self,
        prescriptions: PrescriptionRepository,
        patients: PatientRepository,
        practitioners: PractitionerRepository,
    ) -> None:
        self._prescriptions = prescriptions
        self._patients = patients
        self._practitioners = practitioners

    async def create(
        self,
        *,
        patient_id: str,
        practitioner_id: str,
        medications: list[str],
        notes: str | None = None,
        override_interactions: bool = False,
    ) -> Prescription:
        """Criar uma prescrição.

        Se houver par de medicamentos com interação conhecida e
        ``override_interactions`` for ``False``, levanta
        :class:`DrugInteractionError` (a API traduz para HTTP 409).
        """
        if await self._patients.get(patient_id) is None:
            raise EntityNotFoundError("Paciente", patient_id)
        if await self._practitioners.get(practitioner_id) is None:
            raise EntityNotFoundError("Profissional", practitioner_id)

        conflicts = find_interactions(medications)
        if conflicts and not override_interactions:
            raise DrugInteractionError(conflicts)

        prescription = Prescription(
            patient_id=patient_id,
            practitioner_id=practitioner_id,
            medications=medications,
            notes=notes,
        )
        return await self._prescriptions.add(prescription)

    async def list_for_patient(self, patient_id: str) -> list[Prescription]:
        """Listar as prescrições de um paciente."""
        return await self._prescriptions.list_by_patient(patient_id)
