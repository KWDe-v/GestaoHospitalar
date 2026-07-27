"""Serviço de profissionais de saúde."""
from __future__ import annotations

from hospital.domain.entities import Practitioner
from hospital.domain.errors import EntityNotFoundError
from hospital.repositories.base import PractitionerRepository


class PractitionerService:
    """Casos de uso de cadastro e consulta de profissionais."""

    def __init__(self, practitioners: PractitionerRepository) -> None:
        self._practitioners = practitioners

    async def create(
        self, *, full_name: str, specialty: str, registration: str
    ) -> Practitioner:
        """Cadastrar um novo profissional."""
        practitioner = Practitioner(
            full_name=full_name, specialty=specialty, registration=registration
        )
        return await self._practitioners.add(practitioner)

    async def get(self, practitioner_id: str) -> Practitioner:
        """Recuperar um profissional ou levantar :class:`EntityNotFoundError`."""
        practitioner = await self._practitioners.get(practitioner_id)
        if practitioner is None:
            raise EntityNotFoundError("Profissional", practitioner_id)
        return practitioner

    async def list_all(self) -> list[Practitioner]:
        """Listar todos os profissionais."""
        return await self._practitioners.list_all()
