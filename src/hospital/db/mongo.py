"""Cliente MongoDB assíncrono (motor) com ciclo de vida gerenciado."""
from __future__ import annotations

from typing import TYPE_CHECKING, Any

from hospital.config import Settings

if TYPE_CHECKING:  # pragma: no cover - apenas tipagem
    from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

    Client = AsyncIOMotorClient[dict[str, Any]]
    Database = AsyncIOMotorDatabase[dict[str, Any]]


def create_client(settings: Settings) -> Client:
    """Criar um cliente motor a partir das configurações da aplicação."""
    from motor.motor_asyncio import AsyncIOMotorClient

    return AsyncIOMotorClient(settings.mongo_url)


def get_database(client: Client, settings: Settings) -> Database:
    """Selecionar o banco de dados configurado a partir do cliente."""
    return client[settings.mongo_db]
