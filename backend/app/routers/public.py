import logging
import random
import re
from fastapi import APIRouter, BackgroundTasks, HTTPException, Request

from ..config import get_settings
from ..database import get_db, get_tasa_cup, record_telemetry, serialize_producto
from ..schemas import (
    ConfigOut,
    EncargoCreateIn,
    EncargoCreateOut,
    NotificationResult,
    TelemetryEventIn,
    TicketCreateIn,
    TicketCreateOut,
)
from ..services.whatsapp import (
    BaileysWhatsAppService,
    build_encargo_messages,
    build_ticket_messages,
    format_currency,
    normalize_phone,
)

logger = logging.getLogger("vitralina.public")
router = APIRouter(prefix="/api", tags=["public"])


async def _dispatch_ticket_notifications(
    wa_service: BaileysWhatsAppService,
    *,
    codigo: str,
    seller_phone: str,
    seller_msg: str,
    client_phone: str,
    client_msg: str,
) -> None:
    seller_ok, client_ok, wa_err = await wa_service.send_dual(
        seller_phone=seller_phone,
        seller_message=seller_msg,
        client_phone=client_phone,
        client_message=client_msg,
    )
    with get_db() as conn:
        conn.execute(
            """
            UPDATE tickets
            SET wa_vendedor_enviado = ?, wa_cliente_enviado = ?, wa_error = ?, updated_at = datetime('now')
            WHERE codigo = ?
            """,
            (1 if seller_ok else 0, 1 if client_ok else 0, wa_err, codigo),
        )
    logger.info(
        "Notificaciones ticket %s completadas: vendedor=%s cliente=%s error=%s",
        codigo,
        seller_ok,
        client_ok,
        wa_err,
    )


async def _dispatch_encargo_notifications(
    wa_service: BaileysWhatsAppService,
    *,
    codigo: str,
    seller_phone: str,
    seller_msg: str,
    client_phone: str,
    client_msg: str,
) -> None:
    seller_ok, client_ok, wa_err = await wa_service.send_dual(
        seller_phone=seller_phone,
        seller_message=seller_msg,
        client_phone=client_phone,
        client_message=client_msg,
    )
    with get_db() as conn:
        conn.execute(
            """
            UPDATE encargos
            SET wa_vendedor_enviado = ?, wa_cliente_enviado = ?, wa_error = ?, updated_at = datetime('now')
            WHERE codigo = ?
            """,
            (1 if seller_ok else 0, 1 if client_ok else 0, wa_err, codigo),
        )
    logger.info(
        "Notificaciones encargo %s completadas: vendedor=%s cliente=%s error=%s",
        codigo,
        seller_ok,
        client_ok,
        wa_err,
    )


def _get_wa_service(request: Request) -> BaileysWhatsAppService:
    svc = getattr(request.app.state, "wa_service", None)
    if svc is None:
        return BaileysWhatsAppService()
    return svc


def _sanitize_code(raw: str | None, prefix: str) -> str:
    if raw:
        cleaned = re.sub(r"[^A-Za-z0-9\-]", "", raw.strip().upper())[:24]
        if cleaned:
            return cleaned
    return f"{prefix}-{random.randint(1000, 9999)}"


@router.get("/health")
async def health(request: Request):
    wa_service = _get_wa_service(request)
    wa_status = await wa_service.check_health()
    return {
        "status": "ok",
        "service": "vitralina-api",
        "whatsapp": wa_status,
    }


@router.get("/config", response_model=ConfigOut)
def get_config():
    with get_db() as conn:
        tasa = get_tasa_cup(conn)
    return ConfigOut(tasa_cup=tasa)


@router.get("/productos")
def list_public_productos():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM productos WHERE activo = 1 ORDER BY id ASC"
        ).fetchall()
    items = [serialize_producto(r) for r in rows]
    return {"productos": items, "total": len(items)}


@router.get("/productos/estado")
def get_productos_estado() -> dict[str, bool]:
    with get_db() as conn:
        rows = conn.execute(
            "SELECT producto_id, disponible FROM productos_estado"
        ).fetchall()
    return {str(r["producto_id"]): bool(r["disponible"]) for r in rows}


@router.post("/telemetry", status_code=201)
def create_telemetry_event(payload: TelemetryEventIn, request: Request):
    user_agent = request.headers.get("user-agent", "")
    with get_db() as conn:
        record_telemetry(
            conn,
            event_type=payload.event_type,
            path=payload.path or "/",
            producto_id=payload.producto_id,
            session_id=payload.session_id,
            metadata=payload.metadata,
            user_agent=user_agent,
        )
    return {"ok": True}


@router.post("/tickets", response_model=TicketCreateOut, status_code=201)
async def create_ticket(
    payload: TicketCreateIn,
    background_tasks: BackgroundTasks,
    request: Request,
):
    settings = get_settings()
    try:
        client_phone = normalize_phone(payload.telefono)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    codigo = _sanitize_code(payload.ticket, "VL")

    with get_db() as conn:
        tasa_cup = get_tasa_cup(conn)

        # Verificar colisión de código
        exists = conn.execute("SELECT 1 FROM tickets WHERE codigo = ?", (codigo,)).fetchone()
        if exists:
            codigo = f"VL-{random.randint(10000, 99999)}"

        # Consultar catálogo en DB (`productos` con fallback a `productos_estado`)
        estado_rows = conn.execute(
            "SELECT producto_id, nombre, precio_usd, disponible FROM productos_estado"
        ).fetchall()
        catalog_map: dict[int, dict] = {
            int(r["producto_id"]): {
                "nombre": str(r["nombre"]),
                "precio_usd": float(r["precio_usd"]),
                "disponible": bool(r["disponible"]),
            }
            for r in estado_rows
        }
        prod_rows = conn.execute(
            "SELECT id, nombre, precio_usd, disponible FROM productos WHERE activo = 1"
        ).fetchall()
        for r in prod_rows:
            catalog_map[int(r["id"])] = {
                "nombre": str(r["nombre"]),
                "precio_usd": float(r["precio_usd"]),
                "disponible": bool(r["disponible"]),
            }

        normalized_items = []
        total_usd = 0.0
        for item in payload.items:
            db_prod = catalog_map.get(item.id)
            if db_prod is not None and not bool(db_prod["disponible"]):
                raise HTTPException(
                    status_code=409,
                    detail=f"La pieza '{db_prod['nombre']}' ya no está disponible.",
                )
            unit_price = float(db_prod["precio_usd"]) if db_prod is not None else float(item.precio_usd)
            prod_name = str(db_prod["nombre"]) if db_prod is not None else item.nombre
            subtotal_usd = round(unit_price * item.quantity, 2)
            total_usd = round(total_usd + subtotal_usd, 2)
            normalized_items.append(
                {
                    "producto_id": item.id,
                    "nombre": prod_name,
                    "precio_usd": unit_price,
                    "cantidad": item.quantity,
                    "subtotal_usd": subtotal_usd,
                }
            )

        total_formateado = format_currency(total_usd, payload.moneda, tasa_cup)

        cur = conn.execute(
            """
            INSERT INTO tickets (
                codigo, cliente, telefono_raw, telefono_normalizado,
                moneda, tasa_cup, total_usd, total_formateado, origen, estado
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pendiente')
            """,
            (
                codigo,
                payload.cliente,
                payload.telefono,
                client_phone,
                payload.moneda,
                tasa_cup,
                total_usd,
                total_formateado,
                payload.origen,
            ),
        )
        ticket_id = cur.lastrowid

        for it in normalized_items:
            conn.execute(
                """
                INSERT INTO ticket_items (
                    ticket_id, producto_id, nombre, precio_usd, cantidad, subtotal_usd
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    it["producto_id"],
                    it["nombre"],
                    it["precio_usd"],
                    it["cantidad"],
                    it["subtotal_usd"],
                ),
            )

        record_telemetry(
            conn,
            event_type="ticket_created",
            path="/checkout",
            producto_id=normalized_items[0]["producto_id"] if len(normalized_items) == 1 else None,
            session_id="",
            metadata={
                "codigo": codigo,
                "moneda": payload.moneda,
                "total_usd": total_usd,
                "items_count": len(normalized_items),
                "producto_ids": [it["producto_id"] for it in normalized_items],
            },
            user_agent=request.headers.get("user-agent", ""),
        )

    seller_msg, client_msg = build_ticket_messages(
        codigo=codigo,
        cliente=payload.cliente,
        telefono_normalizado=client_phone,
        moneda=payload.moneda,
        tasa_cup=tasa_cup,
        total_usd=total_usd,
        total_formateado=total_formateado,
        origen=payload.origen,
        items=normalized_items,
    )

    wa_service = _get_wa_service(request)
    background_tasks.add_task(
        _dispatch_ticket_notifications,
        wa_service,
        codigo=codigo,
        seller_phone=settings.seller_phone,
        seller_msg=seller_msg,
        client_phone=client_phone,
        client_msg=client_msg,
    )

    return TicketCreateOut(
        ok=True,
        ticket=codigo,
        estado="pendiente",
        moneda=payload.moneda,
        total_usd=total_usd,
        total_formateado=total_formateado,
        notificaciones=NotificationResult(
            estado="encolado",
            vendedor=False,
            cliente=False,
            detalle="Notificaciones WhatsApp encoladas en segundo plano",
        ),
    )


@router.post("/encargos", response_model=EncargoCreateOut, status_code=201)
async def create_encargo(
    payload: EncargoCreateIn,
    background_tasks: BackgroundTasks,
    request: Request,
):
    settings = get_settings()
    try:
        client_phone = normalize_phone(payload.telefono)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    codigo = _sanitize_code(payload.codigo, "ENC")

    with get_db() as conn:
        exists = conn.execute("SELECT 1 FROM encargos WHERE codigo = ?", (codigo,)).fetchone()
        if exists:
            codigo = f"ENC-{random.randint(10000, 99999)}"

        conn.execute(
            """
            INSERT INTO encargos (
                codigo, cliente, telefono_raw, telefono_normalizado,
                ubicacion, tipo_proyecto, dimensiones, mensaje, estado
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pendiente')
            """,
            (
                codigo,
                payload.cliente,
                payload.telefono,
                client_phone,
                payload.ubicacion or "No especificada",
                payload.tipo_proyecto,
                payload.dimensiones or "A coordinar",
                payload.mensaje,
            ),
        )

        record_telemetry(
            conn,
            event_type="encargo_created",
            path="/encargos",
            producto_id=None,
            session_id="",
            metadata={
                "codigo": codigo,
                "tipo_proyecto": payload.tipo_proyecto,
                "ubicacion": payload.ubicacion or "No especificada",
            },
            user_agent=request.headers.get("user-agent", ""),
        )

    seller_msg, client_msg = build_encargo_messages(
        codigo=codigo,
        cliente=payload.cliente,
        telefono_normalizado=client_phone,
        ubicacion=payload.ubicacion or "No especificada",
        tipo_proyecto=payload.tipo_proyecto,
        dimensiones=payload.dimensiones or "A coordinar",
        mensaje=payload.mensaje,
    )

    wa_service = _get_wa_service(request)
    background_tasks.add_task(
        _dispatch_encargo_notifications,
        wa_service,
        codigo=codigo,
        seller_phone=settings.seller_phone,
        seller_msg=seller_msg,
        client_phone=client_phone,
        client_msg=client_msg,
    )

    return EncargoCreateOut(
        ok=True,
        codigo=codigo,
        estado="pendiente",
        notificaciones=NotificationResult(
            estado="encolado",
            vendedor=False,
            cliente=False,
            detalle="Notificaciones WhatsApp encoladas en segundo plano",
        ),
    )
