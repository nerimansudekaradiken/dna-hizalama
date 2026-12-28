"""Uygulamanın giriş noktası."""

import logging

from fastapi import FastAPI

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

app = FastAPI(title="DNA Dizi Analiz ve Hizalama Aracı")


@app.get("/health")
def health() -> dict[str, str]:
    """Uygulamanın ayakta olduğunu bildirir."""
    return {"status": "ok"}
