import hmac
import json
import sqlite3
from typing import Any, Optional

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, HTTPException, Request, UploadFile

from ..config import get_settings
from ..database import (
    get_config_value,
    get_db,
    get_tasa_cup,
    log_audit,
    serialize_producto,
    set_config_value,
    sync_producto_estado,
)
from ..schemas import (
    AdminConfigUpdateIn,
    AdminLoginIn,
    AdminProductoIn,
    AdminStatusUpdateIn,
    AdminStockUpdateIn,
    AdminUserCreateIn,
    AdminUserUpdateIn,
)
from ..services.analytics import build_analytics_overview, build_analytics_trending
from ..services.auth import (
    create_session,
    get_current_admin,
    hash_password,
    revoke_session,
    serialize_user,
    verify_password,
)
from ..services.images import ImageProcessingError, process_and_save_image
from ..services.whatsapp import build_encargo_messages, build_ticket_messages
from .public import (
    _dispatch_encargo_notifications,
    _dispatch_ticket_notifications,
    _get_wa_service,
)

router = APIRouter(prefix="/api/admin", tags=["admin"])


def _safe_json_loads(raw: str | None) -> dict[str, Any]:
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {"value": parsed}
    except Exception:
        return {}


def _public_user_summary(user: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": user["id"],
        "username": user["username"],
        "nombre": user["nombre"],
        "email": user.get("email", ""),
        "rol": user["rol"],
    }


def _count_active_owners(conn: sqlite3.Connection, exclude_user_id: int | None = None) -> int:
    if exclude_user_id is not None:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM admin_users WHERE rol = 'owner' AND activo = 1 AND id != ?",
            (exclude_user_id,),
        ).fetchone()
    else:
        row = conn.execute(
            "SELECT COUNT(*) AS c FROM admin_users WHERE rol = 'owner' AND activo = 1"
        ).fetchone()
    return int(row["c"]) if row else 0


# ==============================================================================
# AUTHENTICATION
# ==============================================================================


@router.post("/auth/quick-login")
def admin_quick_login():
    settings = get_settings()
    if not settings.allow_quick_admin_login:
        raise HTTPException(status_code=403, detail="Acceso rápido deshabilitado")

    with get_db() as conn:
        row = conn.execute(
            """
            SELECT id, username, nombre, email, rol, activo,
                   last_login_at, created_at, updated_at
            FROM admin_users
            WHERE activo = 1
            ORDER BY CASE WHEN username = 'admin' THEN 0 WHEN rol = 'owner' THEN 1 ELSE 2 END, id ASC
            LIMIT 1
            """
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=401, detail="No existe usuario administrador activo")

        token, _ = create_session(conn, int(row["id"]))
        user = serialize_user(row)
        log_audit(
            conn,
            actor=user["username"],
            action="quick_login",
            entity_type="admin_session",
            entity_id=str(user["id"]),
            details={"method": "quick_login"},
        )
        return {"ok": True, "token": token, "user": _public_user_summary(user)}


@router.post("/auth/login")
def admin_login(payload: AdminLoginIn):
    settings = get_settings()

    with get_db() as conn:
        # Mode 1: admin_key
        if payload.admin_key is not None and payload.admin_key.strip():
            expected = settings.admin_api_key
            if not expected or not hmac.compare_digest(payload.admin_key.strip(), expected):
                raise HTTPException(status_code=401, detail="Clave maestra inválida")

            row = conn.execute(
                """
                SELECT id, username, nombre, email, rol, activo,
                       last_login_at, created_at, updated_at
                FROM admin_users
                WHERE activo = 1
                ORDER BY CASE WHEN username = 'admin' THEN 0 WHEN rol = 'owner' THEN 1 ELSE 2 END, id ASC
                LIMIT 1
                """
            ).fetchone()
            if row is None:
                raise HTTPException(status_code=401, detail="No existe usuario administrador activo")

            token, _ = create_session(conn, int(row["id"]))
            user = serialize_user(row)
            log_audit(
                conn,
                actor=user["username"],
                action="login",
                entity_type="admin_session",
                entity_id=str(user["id"]),
                details={"method": "admin_key"},
            )
            return {"ok": True, "token": token, "user": _public_user_summary(user)}

        # Mode 2: username + password
        username = (payload.username or "").strip()
        password = payload.password or ""
        if not username or not password:
            raise HTTPException(status_code=422, detail="Debe indicar usuario y contraseña o clave maestra")

        row = conn.execute(
            """
            SELECT id, username, nombre, email, rol, password_hash, activo,
                   last_login_at, created_at, updated_at
            FROM admin_users
            WHERE lower(username) = lower(?)
            """,
            (username,),
        ).fetchone()

        if row is None or not bool(row["activo"]) or not verify_password(password, str(row["password_hash"])):
            raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

        token, _ = create_session(conn, int(row["id"]))
        user = serialize_user(row)
        log_audit(
            conn,
            actor=user["username"],
            action="login",
            entity_type="admin_session",
            entity_id=str(user["id"]),
            details={"method": "password"},
        )
        return {"ok": True, "token": token, "user": _public_user_summary(user)}


@router.get("/auth/me")
def admin_me(current_admin: dict[str, Any] = Depends(get_current_admin)):
    return {"user": _public_user_summary(current_admin)}


@router.post("/auth/logout")
def admin_logout(current_admin: dict[str, Any] = Depends(get_current_admin)):
    token = current_admin.get("token")
    with get_db() as conn:
        if token:
            revoke_session(conn, token)
        log_audit(
            conn,
            actor=current_admin["username"],
            action="logout",
            entity_type="admin_session",
            entity_id=str(current_admin["id"]),
        )
    return {"ok": True}


# ==============================================================================
# TICKETS / ÓRDENES
# ==============================================================================


@router.get("/tickets")
def list_tickets(
    estado: Optional[str] = None,
    moneda: Optional[str] = None,
    q: Optional[str] = None,
    limit: int = 100,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    safe_limit = max(1, min(limit, 500))
    clauses = []
    params: list[Any] = []

    if estado and estado.strip():
        clauses.append("estado = ?")
        params.append(estado.strip())
    if moneda and moneda.strip():
        clauses.append("upper(moneda) = upper(?)")
        params.append(moneda.strip())
    if q and q.strip():
        term = f"%{q.strip()}%"
        clauses.append(
            "(codigo LIKE ? OR cliente LIKE ? OR telefono_raw LIKE ? OR telefono_normalizado LIKE ?)"
        )
        params.extend([term, term, term, term])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(safe_limit)

    with get_db() as conn:
        rows = conn.execute(
            f"SELECT * FROM tickets {where_sql} ORDER BY created_at DESC, id DESC LIMIT ?",
            params,
        ).fetchall()
        result = []
        for r in rows:
            d = dict(r)
            items = conn.execute(
                "SELECT producto_id, nombre, precio_usd, cantidad, subtotal_usd FROM ticket_items WHERE ticket_id = ?",
                (r["id"],),
            ).fetchall()
            d["items"] = [dict(it) for it in items]
            result.append(d)
    return {"tickets": result, "total": len(result)}


@router.patch("/tickets/{codigo}")
def update_ticket_status(
    codigo: str,
    payload: AdminStatusUpdateIn,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    code_up = codigo.strip().upper()
    with get_db() as conn:
        existing = conn.execute(
            "SELECT estado, notas_admin FROM tickets WHERE codigo = ?", (code_up,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Ticket no encontrado")

        new_estado = payload.estado if payload.estado is not None else str(existing["estado"])
        new_notas = payload.notas_admin if payload.notas_admin is not None else str(existing["notas_admin"] or "")

        conn.execute(
            """
            UPDATE tickets
            SET estado = ?, notas_admin = ?, updated_at = datetime('now')
            WHERE codigo = ?
            """,
            (new_estado, new_notas, code_up),
        )
        log_audit(
            conn,
            actor=current_admin["username"],
            action="update_ticket",
            entity_type="ticket",
            entity_id=code_up,
            details={"estado": new_estado, "notas_actualizadas": payload.notas_admin is not None},
        )
    return {"ok": True, "codigo": code_up, "estado": new_estado, "notas_admin": new_notas}


@router.delete("/tickets/{codigo}")
def delete_ticket(
    codigo: str,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    code_up = codigo.strip().upper()
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id, cliente, total_usd FROM tickets WHERE codigo = ?", (code_up,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Ticket no encontrado")
        conn.execute("DELETE FROM tickets WHERE codigo = ?", (code_up,))
        log_audit(
            conn,
            actor=current_admin["username"],
            action="delete_ticket",
            entity_type="ticket",
            entity_id=code_up,
            details={"cliente": existing["cliente"], "total_usd": float(existing["total_usd"])},
        )
    return {"ok": True, "codigo": code_up}


@router.post("/tickets/{codigo}/reenviar-wa")
async def resend_ticket_whatsapp(
    codigo: str,
    background_tasks: BackgroundTasks,
    request: Request,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    settings = get_settings()
    code_up = codigo.strip().upper()
    with get_db() as conn:
        row = conn.execute("SELECT * FROM tickets WHERE codigo = ?", (code_up,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Ticket no encontrado")
        items = conn.execute(
            "SELECT producto_id, nombre, precio_usd, cantidad, subtotal_usd FROM ticket_items WHERE ticket_id = ?",
            (row["id"],),
        ).fetchall()
        item_list = [dict(it) for it in items]
        log_audit(
            conn,
            actor=current_admin["username"],
            action="resend_ticket_wa",
            entity_type="ticket",
            entity_id=code_up,
            details={"telefono": row["telefono_normalizado"]},
        )

    seller_msg, client_msg = build_ticket_messages(
        codigo=code_up,
        cliente=str(row["cliente"]),
        telefono_normalizado=str(row["telefono_normalizado"]),
        moneda=str(row["moneda"]),
        tasa_cup=int(row["tasa_cup"]),
        total_usd=float(row["total_usd"]),
        total_formateado=str(row["total_formateado"]),
        origen=str(row["origen"]),
        items=item_list,
    )

    wa_service = _get_wa_service(request)
    background_tasks.add_task(
        _dispatch_ticket_notifications,
        wa_service,
        codigo=code_up,
        seller_phone=settings.seller_phone,
        seller_msg=seller_msg,
        client_phone=str(row["telefono_normalizado"]),
        client_msg=client_msg,
    )

    return {
        "ok": True,
        "codigo": code_up,
        "notificaciones": {
            "estado": "encolado",
            "detalle": "Notificaciones WhatsApp re-encoladas en segundo plano",
        },
    }


# ==============================================================================
# ENCARGOS A MEDIDA
# ==============================================================================


@router.get("/encargos")
def list_encargos(
    estado: Optional[str] = None,
    q: Optional[str] = None,
    limit: int = 100,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    safe_limit = max(1, min(limit, 500))
    clauses = []
    params: list[Any] = []

    if estado and estado.strip():
        clauses.append("estado = ?")
        params.append(estado.strip())
    if q and q.strip():
        term = f"%{q.strip()}%"
        clauses.append(
            "(codigo LIKE ? OR cliente LIKE ? OR telefono_raw LIKE ? OR telefono_normalizado LIKE ? OR tipo_proyecto LIKE ? OR ubicacion LIKE ?)"
        )
        params.extend([term, term, term, term, term, term])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(safe_limit)

    with get_db() as conn:
        rows = conn.execute(
            f"SELECT * FROM encargos {where_sql} ORDER BY created_at DESC, id DESC LIMIT ?",
            params,
        ).fetchall()
    return {"encargos": [dict(r) for r in rows], "total": len(rows)}


@router.patch("/encargos/{codigo}")
def update_encargo_status(
    codigo: str,
    payload: AdminStatusUpdateIn,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    code_up = codigo.strip().upper()
    with get_db() as conn:
        existing = conn.execute(
            "SELECT estado, notas_admin FROM encargos WHERE codigo = ?", (code_up,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Encargo no encontrado")

        new_estado = payload.estado if payload.estado is not None else str(existing["estado"])
        new_notas = payload.notas_admin if payload.notas_admin is not None else str(existing["notas_admin"] or "")

        conn.execute(
            """
            UPDATE encargos
            SET estado = ?, notas_admin = ?, updated_at = datetime('now')
            WHERE codigo = ?
            """,
            (new_estado, new_notas, code_up),
        )
        log_audit(
            conn,
            actor=current_admin["username"],
            action="update_encargo",
            entity_type="encargo",
            entity_id=code_up,
            details={"estado": new_estado, "notas_actualizadas": payload.notas_admin is not None},
        )
    return {"ok": True, "codigo": code_up, "estado": new_estado, "notas_admin": new_notas}


@router.delete("/encargos/{codigo}")
def delete_encargo(
    codigo: str,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    code_up = codigo.strip().upper()
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id, cliente, tipo_proyecto FROM encargos WHERE codigo = ?", (code_up,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Encargo no encontrado")
        conn.execute("DELETE FROM encargos WHERE codigo = ?", (code_up,))
        log_audit(
            conn,
            actor=current_admin["username"],
            action="delete_encargo",
            entity_type="encargo",
            entity_id=code_up,
            details={"cliente": existing["cliente"], "tipo_proyecto": existing["tipo_proyecto"]},
        )
    return {"ok": True, "codigo": code_up}


@router.post("/encargos/{codigo}/reenviar-wa")
async def resend_encargo_whatsapp(
    codigo: str,
    background_tasks: BackgroundTasks,
    request: Request,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    settings = get_settings()
    code_up = codigo.strip().upper()
    with get_db() as conn:
        row = conn.execute("SELECT * FROM encargos WHERE codigo = ?", (code_up,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Encargo no encontrado")
        log_audit(
            conn,
            actor=current_admin["username"],
            action="resend_encargo_wa",
            entity_type="encargo",
            entity_id=code_up,
            details={"telefono": row["telefono_normalizado"]},
        )

    seller_msg, client_msg = build_encargo_messages(
        codigo=code_up,
        cliente=str(row["cliente"]),
        telefono_normalizado=str(row["telefono_normalizado"]),
        ubicacion=str(row["ubicacion"]),
        tipo_proyecto=str(row["tipo_proyecto"]),
        dimensiones=str(row["dimensiones"]),
        mensaje=str(row["mensaje"]),
    )

    wa_service = _get_wa_service(request)
    background_tasks.add_task(
        _dispatch_encargo_notifications,
        wa_service,
        codigo=code_up,
        seller_phone=settings.seller_phone,
        seller_msg=seller_msg,
        client_phone=str(row["telefono_normalizado"]),
        client_msg=client_msg,
    )

    return {
        "ok": True,
        "codigo": code_up,
        "notificaciones": {
            "estado": "encolado",
            "detalle": "Notificaciones WhatsApp re-encoladas en segundo plano",
        },
    }


def _build_public_base_url(request: Request) -> str:
    forwarded_proto = (request.headers.get("x-forwarded-proto") or "").split(",")[0].strip()
    forwarded_host = (request.headers.get("x-forwarded-host") or "").split(",")[0].strip()
    if forwarded_host:
        scheme = forwarded_proto or request.url.scheme or "https"
        return f"{scheme}://{forwarded_host}".rstrip("/")
    base = str(request.base_url).rstrip("/")
    if forwarded_proto == "https" and base.startswith("http://"):
        base = "https://" + base[len("http://"):]
    return base


# ==============================================================================
# IMAGE UPLOAD & WEBP OPTIMIZATION
# ==============================================================================


@router.post("/upload-image")
async def upload_product_image(
    request: Request,
    file: UploadFile = File(...),
    aspect_mode: str = Form("auto"),
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    raw_bytes = await file.read()
    try:
        meta = process_and_save_image(raw_bytes, aspect_mode=aspect_mode)
    except ImageProcessingError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    base_url = _build_public_base_url(request)
    public_url = f"{base_url}{meta['path']}"

    with get_db() as conn:
        log_audit(
            conn,
            actor=current_admin["username"],
            action="upload_image",
            entity_type="image",
            entity_id=meta["filename"],
            details={
                "original_filename": file.filename or "",
                "aspect_mode": meta["aspect_mode"],
                "width": meta["width"],
                "height": meta["height"],
                "size_kb": meta["size_kb"],
                "savings_pct": meta["savings_pct"],
            },
        )

    return {"ok": True, "url": public_url, **meta}


# ==============================================================================
# PRODUCTOS CRUD
# ==============================================================================


@router.get("/productos")
def list_admin_productos(
    categoria: Optional[str] = None,
    disponible: Optional[str] = None,
    q: Optional[str] = None,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    clauses = ["activo = 1"]
    params: list[Any] = []

    if categoria and categoria.strip():
        clauses.append("categoria = ?")
        params.append(categoria.strip())
    if disponible is not None and disponible.strip() != "":
        val = disponible.strip().lower()
        if val in ("1", "true", "si", "sí"):
            clauses.append("disponible = 1")
        elif val in ("0", "false", "no"):
            clauses.append("disponible = 0")
    if q and q.strip():
        term = f"%{q.strip()}%"
        clauses.append(
            "(nombre LIKE ? OR categoria LIKE ? OR subcategoria LIKE ? OR descripcion LIKE ? OR tecnica LIKE ?)"
        )
        params.extend([term, term, term, term, term])

    where_sql = f"WHERE {' AND '.join(clauses)}"
    with get_db() as conn:
        rows = conn.execute(
            f"SELECT * FROM productos {where_sql} ORDER BY id ASC",
            params,
        ).fetchall()
    items = [serialize_producto(r) for r in rows]
    return {"productos": items, "total": len(items)}


@router.post("/productos", status_code=201)
def create_producto(
    payload: AdminProductoIn,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    with get_db() as conn:
        cur = conn.execute(
            """
            INSERT INTO productos (
                nombre, categoria, subcategoria, precio_usd,
                descripcion, dimensiones, tecnica,
                disponible, destacado, stock,
                imagen, imagen_secundaria, activo
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
            """,
            (
                payload.nombre,
                payload.categoria,
                payload.subcategoria,
                float(payload.precio_usd),
                payload.descripcion,
                payload.dimensiones,
                payload.tecnica,
                1 if payload.disponible else 0,
                1 if payload.destacado else 0,
                int(payload.stock),
                payload.imagen,
                payload.imagen_secundaria,
            ),
        )
        prod_id = int(cur.lastrowid)
        sync_producto_estado(
            conn,
            producto_id=prod_id,
            nombre=payload.nombre,
            precio_usd=float(payload.precio_usd),
            disponible=payload.disponible,
            activo=True,
        )
        log_audit(
            conn,
            actor=current_admin["username"],
            action="create_product",
            entity_type="producto",
            entity_id=str(prod_id),
            details={"nombre": payload.nombre, "precio_usd": float(payload.precio_usd)},
        )
        row = conn.execute("SELECT * FROM productos WHERE id = ?", (prod_id,)).fetchone()
    return {"ok": True, "producto": serialize_producto(row)}


@router.put("/productos/{producto_id}")
def update_producto(
    producto_id: int,
    payload: AdminProductoIn,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM productos WHERE id = ? AND activo = 1", (producto_id,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Producto no encontrado")

        conn.execute(
            """
            UPDATE productos
            SET nombre = ?, categoria = ?, subcategoria = ?, precio_usd = ?,
                descripcion = ?, dimensiones = ?, tecnica = ?,
                disponible = ?, destacado = ?, stock = ?,
                imagen = ?, imagen_secundaria = ?, updated_at = datetime('now')
            WHERE id = ?
            """,
            (
                payload.nombre,
                payload.categoria,
                payload.subcategoria,
                float(payload.precio_usd),
                payload.descripcion,
                payload.dimensiones,
                payload.tecnica,
                1 if payload.disponible else 0,
                1 if payload.destacado else 0,
                int(payload.stock),
                payload.imagen,
                payload.imagen_secundaria,
                producto_id,
            ),
        )
        sync_producto_estado(
            conn,
            producto_id=producto_id,
            nombre=payload.nombre,
            precio_usd=float(payload.precio_usd),
            disponible=payload.disponible,
            activo=True,
        )
        log_audit(
            conn,
            actor=current_admin["username"],
            action="update_product",
            entity_type="producto",
            entity_id=str(producto_id),
            details={"nombre": payload.nombre, "precio_usd": float(payload.precio_usd)},
        )
        row = conn.execute("SELECT * FROM productos WHERE id = ?", (producto_id,)).fetchone()
    return {"ok": True, "producto": serialize_producto(row)}


@router.patch("/productos/{producto_id}/estado")
def update_producto_stock(
    producto_id: int,
    payload: AdminStockUpdateIn,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    disp_int = 1 if payload.disponible else 0
    with get_db() as conn:
        cur_p = conn.execute(
            """
            UPDATE productos
            SET disponible = ?, updated_at = datetime('now')
            WHERE id = ? AND activo = 1
            """,
            (disp_int, producto_id),
        )
        cur_e = conn.execute(
            """
            UPDATE productos_estado
            SET disponible = ?, updated_at = datetime('now')
            WHERE producto_id = ?
            """,
            (disp_int, producto_id),
        )
        if cur_p.rowcount == 0 and cur_e.rowcount == 0:
            raise HTTPException(status_code=404, detail="Producto no encontrado")

        # If product exists in productos but was missing from productos_estado, sync it
        if cur_p.rowcount > 0 and cur_e.rowcount == 0:
            row = conn.execute(
                "SELECT nombre, precio_usd FROM productos WHERE id = ?", (producto_id,)
            ).fetchone()
            if row:
                sync_producto_estado(
                    conn,
                    producto_id=producto_id,
                    nombre=str(row["nombre"]),
                    precio_usd=float(row["precio_usd"]),
                    disponible=payload.disponible,
                    activo=True,
                )

        log_audit(
            conn,
            actor=current_admin["username"],
            action="toggle_product_stock",
            entity_type="producto",
            entity_id=str(producto_id),
            details={"disponible": payload.disponible},
        )
    return {"ok": True, "producto_id": producto_id, "disponible": payload.disponible}


@router.delete("/productos/{producto_id}")
def delete_producto(
    producto_id: int,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id, nombre FROM productos WHERE id = ? AND activo = 1", (producto_id,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Producto no encontrado")

        conn.execute(
            """
            UPDATE productos
            SET activo = 0, disponible = 0, updated_at = datetime('now')
            WHERE id = ?
            """,
            (producto_id,),
        )
        sync_producto_estado(
            conn,
            producto_id=producto_id,
            nombre=str(existing["nombre"]),
            precio_usd=0.0,
            disponible=False,
            activo=False,
        )
        log_audit(
            conn,
            actor=current_admin["username"],
            action="delete_product",
            entity_type="producto",
            entity_id=str(producto_id),
            details={"nombre": existing["nombre"]},
        )
    return {"ok": True, "producto_id": producto_id}


# ==============================================================================
# ANALYTICS, TELEMETRY & AUDIT
# ==============================================================================


@router.get("/analytics/overview")
async def analytics_overview(
    request: Request,
    days: int = 30,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    wa_service = _get_wa_service(request)
    wa_health_raw = await wa_service.check_health()
    with get_db() as conn:
        return build_analytics_overview(conn, days=days, wa_health_raw=wa_health_raw)


@router.get("/analytics/trending")
def analytics_trending(
    days: int = 30,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    with get_db() as conn:
        return build_analytics_trending(conn, days=days)


@router.get("/telemetry/events")
def list_telemetry_events(
    limit: int = 80,
    event_type: Optional[str] = None,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    safe_limit = max(1, min(limit, 500))
    clauses = []
    params: list[Any] = []
    if event_type and event_type.strip():
        clauses.append("event_type = ?")
        params.append(event_type.strip())
    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.append(safe_limit)

    with get_db() as conn:
        rows = conn.execute(
            f"SELECT * FROM telemetry_events {where_sql} ORDER BY created_at DESC, id DESC LIMIT ?",
            params,
        ).fetchall()
    events = []
    for r in rows:
        d = dict(r)
        d["metadata"] = _safe_json_loads(d.get("metadata_json"))
        events.append(d)
    return {"events": events, "total": len(events)}


@router.get("/audit")
def list_audit_logs(
    limit: int = 80,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    safe_limit = max(1, min(limit, 500))
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM audit_log ORDER BY created_at DESC, id DESC LIMIT ?",
            (safe_limit,),
        ).fetchall()
    logs = []
    for r in rows:
        d = dict(r)
        d["details"] = _safe_json_loads(d.get("details_json"))
        logs.append(d)
    return {"logs": logs, "total": len(logs)}


# ==============================================================================
# ADMIN USERS & CLIENT DIRECTORY
# ==============================================================================


@router.get("/users")
def list_admin_users(current_admin: dict[str, Any] = Depends(get_current_admin)):
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT id, username, nombre, email, rol, activo,
                   last_login_at, created_at, updated_at
            FROM admin_users
            ORDER BY id ASC
            """
        ).fetchall()
    return {"users": [serialize_user(r) for r in rows]}


@router.post("/users", status_code=201)
def create_admin_user(
    payload: AdminUserCreateIn,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    with get_db() as conn:
        exists = conn.execute(
            "SELECT 1 FROM admin_users WHERE lower(username) = lower(?)",
            (payload.username,),
        ).fetchone()
        if exists is not None:
            raise HTTPException(status_code=409, detail="El nombre de usuario ya existe")

        pw_hash = hash_password(payload.password)
        cur = conn.execute(
            """
            INSERT INTO admin_users (username, nombre, email, rol, password_hash, activo)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                payload.username,
                payload.nombre,
                payload.email,
                payload.rol,
                pw_hash,
                1 if payload.activo else 0,
            ),
        )
        uid = int(cur.lastrowid)
        log_audit(
            conn,
            actor=current_admin["username"],
            action="create_user",
            entity_type="admin_user",
            entity_id=str(uid),
            details={"username": payload.username, "rol": payload.rol},
        )
        row = conn.execute(
            """
            SELECT id, username, nombre, email, rol, activo,
                   last_login_at, created_at, updated_at
            FROM admin_users WHERE id = ?
            """,
            (uid,),
        ).fetchone()
    return {"ok": True, "user": serialize_user(row)}


@router.patch("/users/{user_id}")
def update_admin_user(
    user_id: int,
    payload: AdminUserUpdateIn,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    with get_db() as conn:
        existing = conn.execute(
            """
            SELECT id, username, nombre, email, rol, activo,
                   last_login_at, created_at, updated_at
            FROM admin_users WHERE id = ?
            """,
            (user_id,),
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")

        new_nombre = payload.nombre if payload.nombre is not None else str(existing["nombre"])
        new_email = payload.email if payload.email is not None else str(existing["email"] or "")
        new_rol = payload.rol if payload.rol is not None else str(existing["rol"])
        new_activo = payload.activo if payload.activo is not None else bool(existing["activo"])

        # Protect last active owner
        was_active_owner = str(existing["rol"]) == "owner" and bool(existing["activo"])
        remains_active_owner = new_rol == "owner" and new_activo
        if was_active_owner and not remains_active_owner:
            if _count_active_owners(conn, exclude_user_id=user_id) == 0:
                raise HTTPException(
                    status_code=400,
                    detail="No se puede desactivar o degradar al último propietario activo",
                )

        if payload.password:
            pw_hash = hash_password(payload.password)
            conn.execute(
                """
                UPDATE admin_users
                SET nombre = ?, email = ?, rol = ?, activo = ?, password_hash = ?, updated_at = datetime('now')
                WHERE id = ?
                """,
                (new_nombre, new_email, new_rol, 1 if new_activo else 0, pw_hash, user_id),
            )
        else:
            conn.execute(
                """
                UPDATE admin_users
                SET nombre = ?, email = ?, rol = ?, activo = ?, updated_at = datetime('now')
                WHERE id = ?
                """,
                (new_nombre, new_email, new_rol, 1 if new_activo else 0, user_id),
            )

        if not new_activo:
            conn.execute("DELETE FROM admin_sessions WHERE user_id = ?", (user_id,))

        log_audit(
            conn,
            actor=current_admin["username"],
            action="update_user",
            entity_type="admin_user",
            entity_id=str(user_id),
            details={"rol": new_rol, "activo": new_activo, "password_changed": bool(payload.password)},
        )
        row = conn.execute(
            """
            SELECT id, username, nombre, email, rol, activo,
                   last_login_at, created_at, updated_at
            FROM admin_users WHERE id = ?
            """,
            (user_id,),
        ).fetchone()
    return {"ok": True, "user": serialize_user(row)}


@router.delete("/users/{user_id}")
def delete_admin_user(
    user_id: int,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id, username, rol, activo FROM admin_users WHERE id = ?", (user_id,)
        ).fetchone()
        if existing is None:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")

        if str(existing["rol"]) == "owner" and bool(existing["activo"]):
            if _count_active_owners(conn, exclude_user_id=user_id) == 0:
                raise HTTPException(
                    status_code=400,
                    detail="No se puede eliminar al último propietario activo",
                )

        conn.execute("DELETE FROM admin_users WHERE id = ?", (user_id,))
        log_audit(
            conn,
            actor=current_admin["username"],
            action="delete_user",
            entity_type="admin_user",
            entity_id=str(user_id),
            details={"username": existing["username"]},
        )
    return {"ok": True, "user_id": user_id}


@router.get("/clientes")
def list_clientes(
    q: Optional[str] = None,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    with get_db() as conn:
        ticket_rows = conn.execute(
            """
            SELECT telefono_normalizado, cliente, total_usd, estado, created_at
            FROM tickets
            ORDER BY created_at DESC
            """
        ).fetchall()
        encargo_rows = conn.execute(
            """
            SELECT telefono_normalizado, cliente, created_at
            FROM encargos
            ORDER BY created_at DESC
            """
        ).fetchall()

    clients: dict[str, dict[str, Any]] = {}
    for r in ticket_rows:
        phone = str(r["telefono_normalizado"])
        entry = clients.get(phone)
        if entry is None:
            entry = {
                "telefono_normalizado": phone,
                "nombre": str(r["cliente"]),
                "total_tickets": 0,
                "total_encargos": 0,
                "total_gastado_usd": 0.0,
                "ultima_actividad": str(r["created_at"]),
            }
            clients[phone] = entry
        entry["total_tickets"] += 1
        if str(r["estado"]) != "cancelado":
            entry["total_gastado_usd"] = round(
                entry["total_gastado_usd"] + float(r["total_usd"] or 0.0), 2
            )
        if str(r["created_at"]) > entry["ultima_actividad"]:
            entry["ultima_actividad"] = str(r["created_at"])
            entry["nombre"] = str(r["cliente"])

    for r in encargo_rows:
        phone = str(r["telefono_normalizado"])
        entry = clients.get(phone)
        if entry is None:
            entry = {
                "telefono_normalizado": phone,
                "nombre": str(r["cliente"]),
                "total_tickets": 0,
                "total_encargos": 0,
                "total_gastado_usd": 0.0,
                "ultima_actividad": str(r["created_at"]),
            }
            clients[phone] = entry
        entry["total_encargos"] += 1
        if str(r["created_at"]) > entry["ultima_actividad"]:
            entry["ultima_actividad"] = str(r["created_at"])
            entry["nombre"] = str(r["cliente"])

    items = list(clients.values())
    if q and q.strip():
        needle = q.strip().lower()
        items = [
            c
            for c in items
            if needle in c["nombre"].lower() or needle in c["telefono_normalizado"].lower()
        ]

    items.sort(key=lambda c: c["ultima_actividad"], reverse=True)
    return {"clientes": items, "total": len(items)}


# ==============================================================================
# CONFIGURATION
# ==============================================================================


@router.get("/config")
def get_admin_config(current_admin: dict[str, Any] = Depends(get_current_admin)):
    settings = get_settings()
    with get_db() as conn:
        tasa_cup = get_tasa_cup(conn)
        horario_taller = get_config_value(conn, "horario_taller", "Lunes a Sábado, 9:00 AM - 6:00 PM")
        aviso_banner = get_config_value(conn, "aviso_banner", "")
    return {
        "tasa_cup": tasa_cup,
        "seller_phone": settings.seller_phone,
        "horario_taller": horario_taller,
        "aviso_banner": aviso_banner,
    }


@router.patch("/config")
def update_config(
    payload: AdminConfigUpdateIn,
    current_admin: dict[str, Any] = Depends(get_current_admin),
):
    settings = get_settings()
    changes: dict[str, Any] = {}
    with get_db() as conn:
        if payload.tasa_cup is not None:
            set_config_value(conn, "tasa_cup", str(payload.tasa_cup))
            changes["tasa_cup"] = payload.tasa_cup
        if payload.horario_taller is not None:
            set_config_value(conn, "horario_taller", payload.horario_taller.strip())
            changes["horario_taller"] = payload.horario_taller.strip()
        if payload.aviso_banner is not None:
            set_config_value(conn, "aviso_banner", payload.aviso_banner.strip())
            changes["aviso_banner"] = payload.aviso_banner.strip()

        if changes:
            log_audit(
                conn,
                actor=current_admin["username"],
                action="update_config",
                entity_type="configuracion",
                entity_id="global",
                details=changes,
            )

        tasa_cup = get_tasa_cup(conn)
        horario_taller = get_config_value(conn, "horario_taller", "Lunes a Sábado, 9:00 AM - 6:00 PM")
        aviso_banner = get_config_value(conn, "aviso_banner", "")

    return {
        "ok": True,
        "tasa_cup": tasa_cup,
        "seller_phone": settings.seller_phone,
        "horario_taller": horario_taller,
        "aviso_banner": aviso_banner,
    }
