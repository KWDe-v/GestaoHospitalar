"""Tradução de erros de domínio para respostas HTTP consistentes."""
from __future__ import annotations

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from hospital.domain.errors import (
    AuthenticationError,
    AuthorizationError,
    DomainError,
    DrugInteractionError,
    DuplicateEntityError,
    EntityNotFoundError,
    ScheduleConflictError,
    ValidationError,
)
from hospital.logging import get_logger

_log = get_logger("hospital.errors")

# Mapa de exceção de domínio -> código HTTP.
_STATUS_MAP: dict[type[DomainError], int] = {
    EntityNotFoundError: status.HTTP_404_NOT_FOUND,
    DuplicateEntityError: status.HTTP_409_CONFLICT,
    ScheduleConflictError: status.HTTP_409_CONFLICT,
    DrugInteractionError: status.HTTP_409_CONFLICT,
    ValidationError: status.HTTP_422_UNPROCESSABLE_CONTENT,
    AuthenticationError: status.HTTP_401_UNAUTHORIZED,
    AuthorizationError: status.HTTP_403_FORBIDDEN,
}


def _payload(error: DomainError) -> dict[str, object]:
    """Montar o corpo JSON de erro, incluindo detalhes quando relevantes."""
    body: dict[str, object] = {"error": type(error).__name__, "detail": str(error)}
    if isinstance(error, DrugInteractionError):
        body["interactions"] = [list(pair) for pair in error.pairs]
    return body


async def _domain_error_handler(request: Request, exc: Exception) -> JSONResponse:
    """Converter um :class:`DomainError` na resposta HTTP correspondente."""
    assert isinstance(exc, DomainError)  # garantido pelo registro do handler
    code = _STATUS_MAP.get(type(exc), status.HTTP_400_BAD_REQUEST)
    _log.info("domain.error", type=type(exc).__name__, status=code, detail=str(exc))
    headers = (
        {"WWW-Authenticate": "Bearer"}
        if isinstance(exc, AuthenticationError)
        else None
    )
    return JSONResponse(status_code=code, content=_payload(exc), headers=headers)


def register_exception_handlers(app: FastAPI) -> None:
    """Registrar o handler único de erros de domínio na aplicação."""
    app.add_exception_handler(DomainError, _domain_error_handler)
