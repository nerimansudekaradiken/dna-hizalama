"""Uygulamanın giriş noktası."""

import logging

from fastapi import FastAPI

from src.api.errors import register_error_handlers
from src.api.routes import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = FastAPI(title="DNA Dizi Analiz ve Hizalama Aracı")
app.include_router(router)
register_error_handlers(app)


@app.get("/health")
def health() -> dict[str, str]:
    """Uygulamanın ayakta olduğunu bildirir."""
    return {"status": "ok"}
