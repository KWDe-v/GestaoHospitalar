"""Camada de persistência: interfaces e implementações de repositório.

Cada agregado tem uma **interface** (``Protocol``) e duas implementações
intercambiáveis por injeção de dependência:

* :class:`~hospital.repositories.memory.InMemoryRepository` — usada nos testes
  e em execuções sem MongoDB;
* :class:`~hospital.repositories.motor.MotorRepository` — usada em produção
  sobre o driver assíncrono *motor*.
"""
from hospital.repositories.base import (
    AppointmentRepository,
    MedicalRecordRepository,
    PatientRepository,
    PractitionerRepository,
    PrescriptionRepository,
    Repositories,
    Repository,
    UserRepository,
)

__all__ = [
    "AppointmentRepository",
    "MedicalRecordRepository",
    "PatientRepository",
    "PractitionerRepository",
    "PrescriptionRepository",
    "Repositories",
    "Repository",
    "UserRepository",
]
