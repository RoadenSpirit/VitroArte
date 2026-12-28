from datetime import date, datetime, timedelta, timezone
import sqlite3
from typing import Any

from ..database import get_tasa_cup


def _format_wa_health(wa_health_raw: dict[str, Any] | None) -> dict[str, Any]:
    if not wa_health_raw:
        return {"connected": False, "detail": "Sin estado disponible"}
    if wa_health_raw.get("ok"):
        status_obj = wa_health_raw.get("status")
        if isinstance(status_obj, dict):
            state = status_obj.get("status") or status_obj.get("state") or "Conectado"
            return {"connected": True, "detail": str(state)}
        return {"connected": True, "detail": "Conectado"}
    detail = wa_health_raw.get("error") or (
        f"HTTP {wa_health_raw.get('http_status')}" if wa_health_raw.get("http_status") else "Desconectado"
    )
    return {"connected": False, "detail": str(detail)}


def build_analytics_overview(
    conn: sqlite3.Connection,
    *,
    days: int = 30,
    wa_health_raw: dict[str, Any] | None = None,
) -> dict[str, Any]:
    safe_days = max(1, min(int(days), 365))
    today = datetime.now(timezone.utc).date()
    start_date = today - timedelta(days=safe_days - 1)
    start_str = start_date.isoformat()

    tasa_cup = get_tasa_cup(conn)

    # Prepare daily series map
    series_map: dict[str, dict[str, Any]] = {}
    for i in range(safe_days):
        d_str = (start_date + timedelta(days=i)).isoformat()
        series_map[d_str] = {
            "date": d_str,
            "ingresos_usd": 0.0,
            "tickets": 0,
            "encargos": 0,
        }

    # Tickets in range
    ticket_rows = conn.execute(
        """
        SELECT codigo, moneda, total_usd, estado,
               wa_vendedor_enviado, wa_cliente_enviado,
               date(created_at) AS day
        FROM tickets
        WHERE date(created_at) >= ?
        """,
        (start_str,),
    ).fetchall()

    status_breakdown = {
        "pendiente": 0,
        "confirmado": 0,
        "en_proceso": 0,
        "completado": 0,
        "cancelado": 0,
    }
    currency_breakdown = {
        "USD": {"count": 0, "usd": 0.0},
        "CUP": {"count": 0, "usd": 0.0},
    }

    ingresos_usd = 0.0
    valid_ticket_count = 0
    wa_sent_total = 0
    wa_expected_total = 0

    for row in ticket_rows:
        estado = str(row["estado"] or "pendiente")
        status_breakdown[estado] = status_breakdown.get(estado, 0) + 1
        moneda = str(row["moneda"] or "USD").upper()
        total_val = float(row["total_usd"] or 0.0)
        day_key = str(row["day"] or "")

        wa_expected_total += 2
        wa_sent_total += int(row["wa_vendedor_enviado"] or 0) + int(row["wa_cliente_enviado"] or 0)

        if day_key in series_map:
            series_map[day_key]["tickets"] += 1

        if estado != "cancelado":
            ingresos_usd = round(ingresos_usd + total_val, 2)
            valid_ticket_count += 1
            if day_key in series_map:
                series_map[day_key]["ingresos_usd"] = round(
                    series_map[day_key]["ingresos_usd"] + total_val, 2
                )
            if moneda not in currency_breakdown:
                currency_breakdown[moneda] = {"count": 0, "usd": 0.0}
            currency_breakdown[moneda]["count"] += 1
            currency_breakdown[moneda]["usd"] = round(
                currency_breakdown[moneda]["usd"] + total_val, 2
            )

    # Encargos in range
    encargo_rows = conn.execute(
        """
        SELECT estado, wa_vendedor_enviado, wa_cliente_enviado, date(created_at) AS day
        FROM encargos
        WHERE date(created_at) >= ?
        """,
        (start_str,),
    ).fetchall()

    total_encargos = len(encargo_rows)
    encargos_pendientes = 0
    for row in encargo_rows:
        if row["estado"] == "pendiente":
            encargos_pendientes += 1
        wa_expected_total += 2
        wa_sent_total += int(row["wa_vendedor_enviado"] or 0) + int(row["wa_cliente_enviado"] or 0)
        day_key = str(row["day"] or "")
        if day_key in series_map:
            series_map[day_key]["encargos"] += 1

    # Telemetry in range
    telem_counts = conn.execute(
        """
        SELECT event_type, COUNT(*) AS cnt
        FROM telemetry_events
        WHERE date(created_at) >= ?
        GROUP BY event_type
        """,
        (start_str,),
    ).fetchall()
    telem_map = {str(r["event_type"]): int(r["cnt"]) for r in telem_counts}

    unique_sessions_row = conn.execute(
        """
        SELECT COUNT(DISTINCT session_id) AS cnt
        FROM telemetry_events
        WHERE date(created_at) >= ? AND session_id != ''
        """,
        (start_str,),
    ).fetchone()
    sesiones_unicas = int(unique_sessions_row["cnt"]) if unique_sessions_row else 0

    funnel = {
        "page_view": telem_map.get("page_view", 0),
        "product_view": telem_map.get("product_view", 0),
        "add_to_cart": telem_map.get("add_to_cart", 0),
        "ticket_created": telem_map.get("ticket_created", 0),
    }

    total_visitas = funnel["page_view"]
    tasa_conversion_pct = (
        round((funnel["ticket_created"] / total_visitas) * 100.0, 2)
        if total_visitas > 0
        else 0.0
    )

    wa_delivery_rate = (
        round((wa_sent_total / wa_expected_total) * 100.0, 1)
        if wa_expected_total > 0
        else 0.0
    )

    prod_stats = conn.execute(
        """
        SELECT
            SUM(CASE WHEN activo = 1 THEN 1 ELSE 0 END) AS activos,
            SUM(CASE WHEN activo = 1 AND disponible = 1 THEN 1 ELSE 0 END) AS disponibles
        FROM productos
        """
    ).fetchone()

    productos_activos = int(prod_stats["activos"] or 0) if prod_stats else 0
    productos_disponibles = int(prod_stats["disponibles"] or 0) if prod_stats else 0

    ticket_promedio_usd = (
        round(ingresos_usd / valid_ticket_count, 2) if valid_ticket_count > 0 else 0.0
    )

    return {
        "range_days": safe_days,
        "tasa_cup": tasa_cup,
        "kpis": {
            "ingresos_usd": ingresos_usd,
            "ingresos_cup": round(ingresos_usd * tasa_cup),
            "total_tickets": len(ticket_rows),
            "tickets_completados": status_breakdown["completado"],
            "tickets_pendientes": status_breakdown["pendiente"],
            "tickets_cancelados": status_breakdown["cancelado"],
            "ticket_promedio_usd": ticket_promedio_usd,
            "total_encargos": total_encargos,
            "encargos_pendientes": encargos_pendientes,
            "wa_delivery_rate": wa_delivery_rate,
            "total_visitas": total_visitas,
            "sesiones_unicas": sesiones_unicas,
            "tasa_conversion_pct": tasa_conversion_pct,
            "productos_activos": productos_activos,
            "productos_disponibles": productos_disponibles,
        },
        "sales_series": list(series_map.values()),
        "status_breakdown": status_breakdown,
        "currency_breakdown": currency_breakdown,
        "funnel": funnel,
        "wa_health": _format_wa_health(wa_health_raw),
    }


def build_analytics_trending(conn: sqlite3.Connection, *, days: int = 30) -> dict[str, Any]:
    safe_days = max(1, min(int(days), 365))
    start_date = (datetime.now(timezone.utc).date() - timedelta(days=safe_days - 1)).isoformat()

    products = conn.execute(
        """
        SELECT id, nombre, categoria, precio_usd, disponible, imagen
        FROM productos
        WHERE activo = 1
        ORDER BY id ASC
        """
    ).fetchall()

    sales_rows = conn.execute(
        """
        SELECT ti.producto_id,
               SUM(ti.cantidad) AS unidades,
               SUM(ti.subtotal_usd) AS ingresos
        FROM ticket_items ti
        JOIN tickets t ON t.id = ti.ticket_id
        WHERE t.estado != 'cancelado'
          AND date(t.created_at) >= ?
        GROUP BY ti.producto_id
        """,
        (start_date,),
    ).fetchall()
    sales_map = {
        int(r["producto_id"]): {
            "unidades": int(r["unidades"] or 0),
            "ingresos": round(float(r["ingresos"] or 0.0), 2),
        }
        for r in sales_rows
    }

    telem_rows = conn.execute(
        """
        SELECT producto_id, event_type, COUNT(*) AS cnt
        FROM telemetry_events
        WHERE producto_id IS NOT NULL
          AND date(created_at) >= ?
          AND event_type IN ('product_view', 'add_to_cart')
        GROUP BY producto_id, event_type
        """,
        (start_date,),
    ).fetchall()
    views_map: dict[int, int] = {}
    carts_map: dict[int, int] = {}
    for r in telem_rows:
        pid = int(r["producto_id"])
        if r["event_type"] == "product_view":
            views_map[pid] = int(r["cnt"])
        elif r["event_type"] == "add_to_cart":
            carts_map[pid] = int(r["cnt"])

    trending = []
    for p in products:
        pid = int(p["id"])
        s = sales_map.get(pid, {"unidades": 0, "ingresos": 0.0})
        unidades = s["unidades"]
        ingresos = s["ingresos"]
        vistas = views_map.get(pid, 0)
        carritos = carts_map.get(pid, 0)

        if vistas > 0:
            conversion_pct = round((unidades / vistas) * 100.0, 2)
        else:
            conversion_pct = 100.0 if unidades > 0 else 0.0

        trend_score = round(
            unidades * 10.0 + carritos * 3.0 + vistas * 1.0 + ingresos * 0.05,
            2,
        )

        trending.append(
            {
                "producto_id": pid,
                "nombre": str(p["nombre"]),
                "categoria": str(p["categoria"]),
                "precio_usd": float(p["precio_usd"]),
                "disponible": bool(p["disponible"]),
                "imagen": str(p["imagen"] or ""),
                "unidades_vendidas": unidades,
                "ingresos_usd": ingresos,
                "vistas": vistas,
                "carritos": carritos,
                "conversion_pct": conversion_pct,
                "trend_score": trend_score,
            }
        )

    trending.sort(
        key=lambda x: (
            x["trend_score"],
            x["ingresos_usd"],
            x["unidades_vendidas"],
            x["vistas"],
            -x["producto_id"],
        ),
        reverse=True,
    )

    return {
        "range_days": safe_days,
        "trending": trending,
    }
