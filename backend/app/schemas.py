from typing import Any, Literal, Optional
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
    marca: str = "Vitralia"


class TelemetryEventIn(BaseModel):
    event_type: str = Field(..., min_length=2, max_length=64)
    path: str = Field("/", max_length=255)
    producto_id: Optional[int] = Field(None, ge=1)
    session_id: str = Field("", max_length=120)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("event_type", "path", "session_id")
    @classmethod
    def strip_telemetry_fields(cls, v: str) -> str:
        return v.strip()


# --- Admin Auth ---

class AdminLoginIn(BaseModel):
    username: Optional[str] = Field(None, max_length=80)
    password: Optional[str] = Field(None, max_length=200)
    admin_key: Optional[str] = Field(None, max_length=200)


# --- Admin Orders / Encargos ---

OrderEstado = Literal["pendiente", "confirmado", "en_proceso", "completado", "cancelado"]


class AdminStatusUpdateIn(BaseModel):
    estado: Optional[OrderEstado] = None
    notas_admin: Optional[str] = Field(None, max_length=2000)


class AdminStockUpdateIn(BaseModel):
    disponible: bool


# --- Admin Products CRUD ---

class AdminProductoIn(BaseModel):
    nombre: str = Field(..., min_length=2, max_length=200)
    categoria: str = Field("Lámparas", min_length=1, max_length=80)
    subcategoria: str = Field("", max_length=120)
    precio_usd: float = Field(0, ge=0, le=1000000)
    descripcion: str = Field("", max_length=3000)
    dimensiones: str = Field("", max_length=200)
    tecnica: str = Field("", max_length=250)
    disponible: bool = True
    destacado: bool = False
    stock: int = Field(1, ge=0, le=10000)
    imagen: str = Field("", max_length=500)
    imagen_secundaria: str = Field("", max_length=500)

    @field_validator(
        "nombre", "categoria", "subcategoria", "descripcion",
        "dimensiones", "tecnica", "imagen", "imagen_secundaria"
    )
    @classmethod
    def strip_product_text(cls, v: str) -> str:
        return v.strip()


# --- Admin Users ---

AdminRol = Literal["owner", "admin", "operador"]


class AdminUserCreateIn(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    nombre: str = Field(..., min_length=2, max_length=120)
    email: str = Field("", max_length=150)
    rol: AdminRol = "operador"
    password: str = Field(..., min_length=4, max_length=200)
    activo: bool = True

    @field_validator("username", "nombre", "email")
    @classmethod
    def strip_user_fields(cls, v: str) -> str:
        return v.strip()


class AdminUserUpdateIn(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2, max_length=120)
    email: Optional[str] = Field(None, max_length=150)
    rol: Optional[AdminRol] = None
    activo: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=4, max_length=200)

    @field_validator("nombre", "email")
    @classmethod
    def strip_optional_user_fields(cls, v: Optional[str]) -> Optional[str]:
        return v.strip() if v is not None else None


# --- Admin Config ---

class AdminConfigUpdateIn(BaseModel):
    tasa_cup: Optional[int] = Field(None, ge=1, le=50000)
    horario_taller: Optional[str] = Field(None, max_length=250)
    aviso_banner: Optional[str] = Field(None, max_length=500)
