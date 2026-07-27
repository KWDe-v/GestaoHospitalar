"""Serviço de agendamento de consultas com prevenção de conflito."""
from __future__ import annotations

from datetime import datetime

from hospital.clinical import overlaps
from hospital.domain.entities import Appointment
from hospital.domain.enums import AppointmentStatus
from hospital.domain.errors import EntityNotFoundError, ScheduleConflictError, ValidationError
from hospital.repositories.base import (
    AppointmentRepository,
    PatientRepository,
    PractitionerRepository,
)


def _to_epoch_minutes(moment: datetime) -> int:
    """Converter um instante para minutos epoch (inteiro), base de comparação."""
    return int(moment.timestamp() // 60)


class AppointmentService:
    """Casos de uso de agenda: agendar, listar e cancelar consultas."""

    def __init__(
        self,
        appointments: AppointmentRepository,
        patients: PatientRepository,
        practitioners: PractitionerRepository,
    ) -> None:
        self._appointments = appointments
        self._patients = patients
        self._practitioners = practitioners

    async def schedule(
        self,
        *,
        patient_id: str,
        practitioner_id: str,
        start: datetime,
        end: datetime,
        reason: str | None = None,
    ) -> Appointment:
        """Agendar uma consulta, rejeitando conflitos de horário (409).

        Um conflito ocorre quando o mesmo profissional já tem uma consulta
        ativa cujo intervalo se sobrepõe ao novo (:func:`clinical.overlaps`).
        """
        if end <= start:
            raise ValidationError("O término deve ser posterior ao início")
        if await self._patients.get(patient_id) is None:
            raise EntityNotFoundError("Paciente", patient_id)
        if await self._practitioners.get(practitioner_id) is None:
            raise EntityNotFoundError("Profissional", practitioner_id)

        new_start = _to_epoch_minutes(start)
        new_end = _to_epoch_minutes(end)
        existing = await self._appointments.list_by_practitioner(practitioner_id)
        for booked in existing:
            if booked.status != AppointmentStatus.SCHEDULED:
                continue
            if overlaps(
                new_start,
                new_end,
                _to_epoch_minutes(booked.start),
                _to_epoch_minutes(booked.end),
            ):
                raise ScheduleConflictError(practitioner_id)

        appointment = Appointment(
            patient_id=patient_id,
            practitioner_id=practitioner_id,
            start=start,
            end=end,
            reason=reason,
        )
        return await self._appointments.add(appointment)

    async def get(self, appointment_id: str) -> Appointment:
        """Recuperar uma consulta ou levantar :class:`EntityNotFoundError`."""
        appointment = await self._appointments.get(appointment_id)
        if appointment is None:
            raise EntityNotFoundError("Consulta", appointment_id)
        return appointment

    async def list_all(self) -> list[Appointment]:
        """Listar todas as consultas."""
        return await self._appointments.list_all()

    async def list_for_patient(self, patient_id: str) -> list[Appointment]:
        """Listar as consultas de um paciente."""
        return await self._appointments.list_by_patient(patient_id)

    async def cancel(self, appointment_id: str) -> Appointment:
        """Cancelar uma consulta, liberando o horário para reagendamento."""
        appointment = await self.get(appointment_id)
        cancelled = appointment.model_copy(update={"status": AppointmentStatus.CANCELLED})
        return await self._appointments.update(cancelled)
