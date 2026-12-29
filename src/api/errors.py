"""Hataların HTTP yanıtına çevrilmesi. Her hata `{"detail": "<açıklama>"}` biçimindedir."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.core.sequence import InvalidSequenceError
from src.models.database import DatabaseUnavailableError

logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(InvalidSequenceError, _invalid_sequence)
    app.add_exception_handler(RequestValidationError, _invalid_request)
    app.add_exception_handler(DatabaseUnavailableError, _database_unavailable)


def _invalid_sequence(_: Request, error: InvalidSequenceError) -> JSONResponse:
    # Mesaj geçersiz karakteri içerir; UTF-8'e çevrilemeyen karakter yanıtı bozmasın diye "?" olur.
    detail = str(error).encode("utf-8", "replace").decode("utf-8")
    return JSONResponse(status_code=422, content={"detail": detail})


def _invalid_request(_: Request, error: RequestValidationError) -> JSONResponse:
    """Eksik alan, yanlış tür veya sınır dışı puan."""
    # Bozuk JSON'da `loc` alan adı yerine karakter konumu (sayı) içerir; o durumda ad yoktur.
    names = {item["loc"][-1] for item in error.errors()}
    fields = sorted(name for name in names if isinstance(name, str) and name != "body")
    detail = f"Eksik veya geçersiz alan: {', '.join(fields)}." if fields else "Geçersiz istek."
    return JSONResponse(status_code=422, content={"detail": detail})


def _database_unavailable(_: Request, error: DatabaseUnavailableError) -> JSONResponse:
    logger.error("Veritabanı kullanılamıyor", exc_info=error)
    return JSONResponse(
        status_code=503, content={"detail": "Geçmişe şu anda ulaşılamıyor."}
    )
