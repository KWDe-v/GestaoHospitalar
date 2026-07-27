"""Serviço de prontuário eletrônico versionado."""
from __future__ import annotations

from hospital.domain.entities import MedicalRecord
from hospital.domain.errors import EntityNotFoundError
from hospital.repositories.base import MedicalRecordRepository, PatientRepository


class MedicalRecordService:
    """Casos de uso de prontuário: cada atualização gera uma nova versão.

    As versões anteriores nunca são sobrescritas nem removidas — o histórico
    completo é preservado, o que é essencial para rastreabilidade clínica.
    """

    def __init__(
        self, records: MedicalRecordRepository, patients: PatientRepository
    ) -> None:
        self._records = records
        self._patients = patients

    async def add_version(
        self, *, patient_id: str, content: str, author_id: str
    ) -> MedicalRecord:
        """Criar a próxima versão do prontuário do paciente."""
        if await self._patients.get(patient_id) is None:
            raise EntityNotFoundError("Paciente", patient_id)
        existing = await self._records.list_by_patient(patient_id)
        next_version = max((record.version for record in existing), default=0) + 1
        record = MedicalRecord(
            patient_id=patient_id,
            version=next_version,
            content=content,
            author_id=author_id,
        )
        return await self._records.add(record)

    async def list_versions(self, patient_id: str) -> list[MedicalRecord]:
        """Listar todas as versões do prontuário, em ordem crescente."""
        if await self._patients.get(patient_id) is None:
            raise EntityNotFoundError("Paciente", patient_id)
        return await self._records.list_by_patient(patient_id)

    async def latest(self, patient_id: str) -> MedicalRecord:
        """Recuperar a versão mais recente do prontuário."""
        versions = await self.list_versions(patient_id)
        if not versions:
            raise EntityNotFoundError("Prontuário", patient_id)
        return versions[-1]
