"""Camada de interface HTTP: roteadores FastAPI por agregado."""
from hospital.api.appointments import router as appointments_router
from hospital.api.auth import router as auth_router
from hospital.api.patients import router as patients_router
from hospital.api.practitioners import router as practitioners_router
from hospital.api.prescriptions import router as prescriptions_router
from hospital.api.records import router as records_router

__all__ = [
    "appointments_router",
    "auth_router",
    "patients_router",
    "practitioners_router",
    "prescriptions_router",
    "records_router",
]
