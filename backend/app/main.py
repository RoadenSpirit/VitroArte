from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import httpx

from .config import get_settings
from .database import init_db
from .routers import admin, public
from .services.images import ensure_uploads_dir
from .services.whatsapp import BaileysWhatsAppService


class CachedStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        if response.status_code == 200:
            response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
        return response

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    init_db()
    http_client = httpx.AsyncClient(timeout=settings.baileys_timeout_seconds)
    app.state.http_client = http_client
    app.state.wa_service = BaileysWhatsAppService(http_client)
    try:
        yield
    finally:
        await http_client.aclose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="Vitralia API",
        version="2.0.0",
        description="Microservicio de pedidos, encargos a medida, panel de administración y notificaciones WhatsApp (Baileys) para Vitralia.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "x-admin-key", "Authorization"],
    )

    app.include_router(public.router)
    app.include_router(admin.router)

    uploads_dir = ensure_uploads_dir()
    app.mount("/uploads", CachedStaticFiles(directory=str(uploads_dir)), name="uploads")
    return app


app = create_app()
