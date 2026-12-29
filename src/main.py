"""Uygulamanın giriş noktası."""

import logging
from pathlib import Path

from fastapi import FastAPI, Response
from fastapi.staticfiles import StaticFiles
from starlette.types import Scope

from src.api.errors import register_error_handlers
from src.api.routes import router

WEB_DIR = Path(__file__).parent / "web"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)


class WebFiles(StaticFiles):
    """Tarayıcının, güncellenen arayüzün eski kopyasını göstermesini önler."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        response = await super().get_response(path, scope)
        # "no-cache": tarayıcı dosyayı saklar ama kullanmadan önce değişip değişmediğini sorar.
        response.headers["Cache-Control"] = "no-cache"
        return response


app = FastAPI(title="DNA Dizi Analiz ve Hizalama Aracı")
app.include_router(router)
register_error_handlers(app)


@app.get("/health")
def health() -> dict[str, str]:
    """Uygulamanın ayakta olduğunu bildirir."""
    return {"status": "ok"}


# "/" bütün adresleri karşıladığı için arayüz, diğer uç noktalardan sonra eklenir.
app.mount("/", WebFiles(directory=WEB_DIR, html=True), name="web")
