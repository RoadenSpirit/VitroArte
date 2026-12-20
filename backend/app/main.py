from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx

from .config import get_settings
from .database import init_db
from .routers import admin, public
from .services.whatsapp import BaileysWhatsAppService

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
        title="Vitralina API",
        version="1.0.0",
        description="Microservicio de pedidos, encargos a medida y notificaciones WhatsApp (Baileys) para Vitralina.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "x-admin-key"],
    )

    app.include_router(public.router)
    app.include_router(admin.router)
    return app


app = create_app()
