from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


class TicketItemIn(BaseModel):
    id: int = Field(..., ge=1)
    nombre: str = Field(..., min_length=1, max_length=200)
    precio_usd: float = Field(..., ge=0)
    quantity: int = Field(1, ge=1, le=99)
    imagen: Optional[str] = None
    categoria: Optional[str] = None


class TicketCreateIn(BaseModel):
    ticket: Optional[str] = Field(None, max_length=32)
    cliente: str = Field(..., min_length=2, max_length=120)
    telefono: str = Field(..., min_length=8, max_length=32)
    moneda: Literal["USD", "CUP"] = "USD"
    total: Optional[str] = None
    total_usd: Optional[float] = None
    origen: Literal["carrito", "compra_rapida"] = "carrito"
    items: list[TicketItemIn] = Field(..., min_length=1, max_length=50)

    @field_validator("cliente", "telefono")
    @classmethod
    def strip_text(cls, v: str) -> str:
        return v.strip()


class NotificationResult(BaseModel):
    estado: Literal["encolado", "enviado", "error"] = "encolado"
    vendedor: bool = False
    cliente: bool = False
    detalle: Optional[str] = None


class TicketCreateOut(BaseModel):
    ok: bool = True
    ticket: str
    estado: str
    moneda: str
    total_usd: float
    total_formateado: str
    notificaciones: NotificationResult


class EncargoCreateIn(BaseModel):
    codigo: Optional[str] = Field(None, max_length=32)
    cliente: str = Field(..., min_length=2, max_length=120)
    telefono: str = Field(..., min_length=8, max_length=32)
    ubicacion: str = Field("No especificada", max_length=150)
    tipo_proyecto: str = Field(..., min_length=2, max_length=150)
    dimensiones: str = Field("A coordinar", max_length=150)
    mensaje: str = Field(..., min_length=3, max_length=2000)

    @field_validator("cliente", "telefono", "ubicacion", "tipo_proyecto", "dimensiones", "mensaje")
    @classmethod
    def strip_fields(cls, v: str) -> str:
        return v.strip()


class EncargoCreateOut(BaseModel):
    ok: bool = True
    codigo: str
    estado: str
    notificaciones: NotificationResult


class ConfigOut(BaseModel):
    tasa_cup: int
    monedas: list[str] = ["USD", "CUP"]
    marca: str = "Vitralina"


class AdminStatusUpdateIn(BaseModel):
    estado: Literal["pendiente", "confirmado", "en_proceso", "completado", "cancelado"]


class AdminStockUpdateIn(BaseModel):
    disponible: bool


class AdminConfigUpdateIn(BaseModel):
    tasa_cup: int = Field(..., ge=1, le=50000)
