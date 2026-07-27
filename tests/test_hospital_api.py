"""Testes de integração dos endpoints de domínio (via AsyncClient ASGI)."""
from __future__ import annotations

from httpx import AsyncClient


async def _create_patient(client: AsyncClient, headers: dict[str, str]) -> str:
    response = await client.post(
        "/patients",
        headers=headers,
        json={
            "full_name": "Maria Clara",
            "birth_date": "2000-06-01",
            "sex": "female",
            "height_m": 1.7,
            "weight_kg": 68.0,
        },
    )
    assert response.status_code == 201, response.text
    return str(response.json()["id"])


async def _create_practitioner(client: AsyncClient, headers: dict[str, str]) -> str:
    response = await client.post(
        "/practitioners",
        headers=headers,
        json={
            "full_name": "Dr. House",
            "specialty": "Clínica Geral",
            "registration": "CRM-1234",
        },
    )
    assert response.status_code == 201, response.text
    return str(response.json()["id"])


async def test_create_patient_computes_age_and_bmi(
    client: AsyncClient, admin_headers: dict[str, str]
) -> None:
    response = await client.post(
        "/patients",
        headers=admin_headers,
        json={
            "full_name": "Pedro Alves",
            "birth_date": "1990-01-01",
            "sex": "male",
            "height_m": 2.0,
            "weight_kg": 80.0,
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["bmi"] == 20.0
    assert body["age"] >= 35


async def test_schedule_appointment_and_reject_conflict(
    client: AsyncClient, admin_headers: dict[str, str]
) -> None:
    patient_id = await _create_patient(client, admin_headers)
    practitioner_id = await _create_practitioner(client, admin_headers)

    first = await client.post(
        "/appointments",
        headers=admin_headers,
        json={
            "patient_id": patient_id,
            "practitioner_id": practitioner_id,
            "start": "2026-08-01T10:00:00+00:00",
            "end": "2026-08-01T10:30:00+00:00",
            "reason": "Consulta inicial",
        },
    )
    assert first.status_code == 201, first.text

    conflict = await client.post(
        "/appointments",
        headers=admin_headers,
        json={
            "patient_id": patient_id,
            "practitioner_id": practitioner_id,
            "start": "2026-08-01T10:15:00+00:00",
            "end": "2026-08-01T10:45:00+00:00",
        },
    )
    assert conflict.status_code == 409, conflict.text

    adjacent = await client.post(
        "/appointments",
        headers=admin_headers,
        json={
            "patient_id": patient_id,
            "practitioner_id": practitioner_id,
            "start": "2026-08-01T10:30:00+00:00",
            "end": "2026-08-01T11:00:00+00:00",
        },
    )
    assert adjacent.status_code == 201, adjacent.text


async def test_medical_record_versioning_preserves_history(
    client: AsyncClient, doctor_headers: dict[str, str], admin_headers: dict[str, str]
) -> None:
    patient_id = await _create_patient(client, admin_headers)

    first = await client.post(
        f"/records/{patient_id}/versions",
        headers=doctor_headers,
        json={"content": "Primeira avaliação."},
    )
    assert first.status_code == 201, first.text
    assert first.json()["version"] == 1

    second = await client.post(
        f"/records/{patient_id}/versions",
        headers=doctor_headers,
        json={"content": "Segunda avaliação, evolução clínica."},
    )
    assert second.status_code == 201, second.text
    assert second.json()["version"] == 2

    listing = await client.get(f"/records/{patient_id}/versions", headers=doctor_headers)
    assert listing.status_code == 200
    versions = listing.json()
    assert [item["version"] for item in versions] == [1, 2]
    assert versions[0]["content"] == "Primeira avaliação."


async def test_prescription_interaction_alert(
    client: AsyncClient, doctor_headers: dict[str, str], admin_headers: dict[str, str]
) -> None:
    patient_id = await _create_patient(client, admin_headers)
    practitioner_id = await _create_practitioner(client, admin_headers)

    conflict = await client.post(
        "/prescriptions",
        headers=doctor_headers,
        json={
            "patient_id": patient_id,
            "practitioner_id": practitioner_id,
            "medications": ["Warfarin", "Aspirin"],
        },
    )
    assert conflict.status_code == 409, conflict.text
    assert conflict.json()["interactions"]

    override = await client.post(
        "/prescriptions",
        headers=doctor_headers,
        json={
            "patient_id": patient_id,
            "practitioner_id": practitioner_id,
            "medications": ["Warfarin", "Aspirin"],
            "override_interactions": True,
        },
    )
    assert override.status_code == 201, override.text


async def test_safe_prescription_created(
    client: AsyncClient, doctor_headers: dict[str, str], admin_headers: dict[str, str]
) -> None:
    patient_id = await _create_patient(client, admin_headers)
    practitioner_id = await _create_practitioner(client, admin_headers)
    response = await client.post(
        "/prescriptions",
        headers=doctor_headers,
        json={
            "patient_id": patient_id,
            "practitioner_id": practitioner_id,
            "medications": ["Paracetamol", "Amoxicillin"],
        },
    )
    assert response.status_code == 201, response.text
