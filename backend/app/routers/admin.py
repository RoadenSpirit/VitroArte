import hmac
from fastapi import APIRouter, Depends, Header, HTTPException

from ..config import get_settings
from ..database import get_db
from ..schemas import AdminConfigUpdateIn, AdminStatusUpdateIn, AdminStockUpdateIn

router = APIRouter(prefix="/api/admin", tags=["admin"])


def require_admin_key(x_admin_key: str = Header(default="")) -> None:
    expected = get_settings().admin_api_key
    if not expected or not hmac.compare_digest(x_admin_key, expected):
        raise HTTPException(status_code=401, detail="Unauthorized admin key")


@router.get("/tickets", dependencies=[Depends(require_admin_key)])
def list_tickets(limit: int = 50):
    safe_limit = max(1, min(limit, 200))
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM tickets ORDER BY created_at DESC LIMIT ?", (safe_limit,)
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


@router.patch("/tickets/{codigo}", dependencies=[Depends(require_admin_key)])
def update_ticket_status(codigo: str, payload: AdminStatusUpdateIn):
    with get_db() as conn:
        cur = conn.execute(
            "UPDATE tickets SET estado = ?, updated_at = datetime('now') WHERE codigo = ?",
            (payload.estado, codigo.upper()),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Ticket no encontrado")
    return {"ok": True, "codigo": codigo.upper(), "estado": payload.estado}


@router.get("/encargos", dependencies=[Depends(require_admin_key)])
def list_encargos(limit: int = 50):
    safe_limit = max(1, min(limit, 200))
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM encargos ORDER BY created_at DESC LIMIT ?", (safe_limit,)
        ).fetchall()
    return {"encargos": [dict(r) for r in rows], "total": len(rows)}


@router.patch("/encargos/{codigo}", dependencies=[Depends(require_admin_key)])
def update_encargo_status(codigo: str, payload: AdminStatusUpdateIn):
    with get_db() as conn:
        cur = conn.execute(
            "UPDATE encargos SET estado = ?, updated_at = datetime('now') WHERE codigo = ?",
            (payload.estado, codigo.upper()),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Encargo no encontrado")
    return {"ok": True, "codigo": codigo.upper(), "estado": payload.estado}


@router.patch("/productos/{producto_id}/estado", dependencies=[Depends(require_admin_key)])
def update_producto_stock(producto_id: int, payload: AdminStockUpdateIn):
    with get_db() as conn:
        cur = conn.execute(
            """
            UPDATE productos_estado
            SET disponible = ?, updated_at = datetime('now')
            WHERE producto_id = ?
            """,
            (1 if payload.disponible else 0, producto_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"ok": True, "producto_id": producto_id, "disponible": payload.disponible}


@router.patch("/config", dependencies=[Depends(require_admin_key)])
def update_config(payload: AdminConfigUpdateIn):
    with get_db() as conn:
        conn.execute(
            """
            INSERT INTO configuracion (clave, valor, updated_at)
            VALUES ('tasa_cup', ?, datetime('now'))
            ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor, updated_at = datetime('now')
            """,
            (str(payload.tasa_cup),),
        )
    return {"ok": True, "tasa_cup": payload.tasa_cup}
