"""Testes de autenticação e autorização."""
from __future__ import annotations

from httpx import AsyncClient


async def test_login_success(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/token", json={"username": "admin", "password": "admin123"}
    )
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


async def test_login_invalid_credentials(client: AsyncClient) -> None:
    response = await client.post(
        "/auth/token", json={"username": "admin", "password": "wrong"}
    )
    assert response.status_code == 401


async def test_write_requires_authentication(client: AsyncClient) -> None:
    response = await client.post(
        "/patients",
        json={"full_name": "Sem Token", "birth_date": "2000-01-01", "sex": "male"},
    )
    assert response.status_code == 401


async def test_register_requires_admin(
    client: AsyncClient, doctor_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/auth/register",
        headers=doctor_headers,
        json={"username": "novo", "password": "segredo123", "role": "staff"},
    )
    assert response.status_code == 403


async def test_admin_can_register(
    client: AsyncClient, admin_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/auth/register",
        headers=admin_headers,
        json={"username": "novo", "password": "segredo123", "role": "staff"},
    )
    assert response.status_code == 201
    assert response.json()["username"] == "novo"


async def test_staff_cannot_write_medical_record(
    client: AsyncClient, admin_headers: dict[str, str]
) -> None:
    patient = await client.post(
        "/patients",
        headers=admin_headers,
        json={"full_name": "Paciente", "birth_date": "1995-02-02", "sex": "female"},
    )
    patient_id = patient.json()["id"]

    staff_login = await client.post(
        "/auth/token", json={"username": "staff", "password": "staff123"}
    )
    staff_headers = {"Authorization": f"Bearer {staff_login.json()['access_token']}"}

    response = await client.post(
        f"/records/{patient_id}/versions",
        headers=staff_headers,
        json={"content": "Tentativa indevida"},
    )
    assert response.status_code == 403
