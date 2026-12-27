from datetime import datetime, timezone
import logging
import re
from typing import Iterable

import httpx

from ..config import get_settings

logger = logging.getLogger("vitralina.whatsapp")


def normalize_phone(raw_phone: str) -> str:
    """
    Normaliza un teléfono para Baileys WhatsApp API (solo dígitos con código de país).
    - Elimina espacios, guiones, paréntesis y '+'.
    - Quita prefijo internacional '00' si existe.
    - Si el usuario escribe un móvil cubano de 8 dígitos (empezando por 5 o 6),
      antepone automáticamente '53'.
    """
    digits = re.sub(r"\D+", "", raw_phone or "")
    if digits.startswith("00"):
        digits = digits[2:]
    if len(digits) == 8 and digits[0] in ("5", "6"):
        digits = f"53{digits}"
    if len(digits) < 8 or len(digits) > 15:
        raise ValueError("Número de WhatsApp inválido. Incluye el código de país (mínimo 8 dígitos).")
    return digits


def format_currency(amount_usd: float, moneda: str, tasa_cup: int) -> str:
    if moneda == "CUP":
        converted = round(amount_usd * tasa_cup)
        return f"${converted:,} CUP"
    if float(amount_usd).is_integer():
        return f"${int(amount_usd):,} USD"
    return f"${amount_usd:,.2f} USD"


def build_ticket_messages(
    *,
    codigo: str,
    cliente: str,
    telefono_normalizado: str,
    moneda: str,
    tasa_cup: int,
    total_usd: float,
    total_formateado: str,
    origen: str,
    items: Iterable[dict],
) -> tuple[str, str]:
    now_str = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")
    origen_label = "Compra rápida" if origen == "compra_rapida" else "Carrito web"

    lines = []
    for item in items:
        qty = int(item["cantidad"])
        sub_usd = float(item["subtotal_usd"])
        sub_fmt = format_currency(sub_usd, moneda, tasa_cup)
        lines.append(f"• {qty}× {item['nombre']} — {sub_fmt}")
    items_block = "\n".join(lines)

    seller_msg = (
        f"🏺 *NUEVO PEDIDO VITRALINA* · *#{codigo}*\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"👤 *Cliente:* {cliente}\n"
        f"📱 *WhatsApp:* +{telefono_normalizado}\n"
        f"🛒 *Origen:* {origen_label}\n"
        f"💱 *Moneda:* {moneda}"
        + (f" (tasa {tasa_cup} CUP/USD)" if moneda == "CUP" else "")
        + f"\n\n*Detalle del pedido:*\n{items_block}\n\n"
        f"💰 *TOTAL:* {total_formateado}"
        + (f" (ref. ${total_usd:,.0f} USD)" if moneda == "CUP" else "")
        + f"\n🕒 {now_str}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"Responde directamente al cliente para coordinar entrega y pago."
    )

    client_msg = (
        f"✨ *VITRALINA · Comprobante de Pedido #{codigo}*\n\n"
        f"Hola *{cliente}*, recibimos tu solicitud correctamente.\n\n"
        f"*Resumen de tu pedido:*\n{items_block}\n\n"
        f"💰 *Total estimado:* {total_formateado}\n\n"
        f"Nuestro taller revisará tu reserva y se pondrá en contacto contigo por este mismo WhatsApp para confirmar detalles de entrega y pago.\n\n"
        f"Gracias por elegir *Vitralina* — Iluminación & Vitrales de Autor."
    )

    return seller_msg, client_msg


def build_encargo_messages(
    *,
    codigo: str,
    cliente: str,
    telefono_normalizado: str,
    ubicacion: str,
    tipo_proyecto: str,
    dimensiones: str,
    mensaje: str,
) -> tuple[str, str]:
    now_str = datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M UTC")

    seller_msg = (
        f"📐 *NUEVO ENCARGO A MEDIDA VITRALINA* · *#{codigo}*\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"👤 *Cliente:* {cliente}\n"
        f"📱 *WhatsApp:* +{telefono_normalizado}\n"
        f"📍 *Ubicación:* {ubicacion}\n"
        f"🏛️ *Tipo de obra:* {tipo_proyecto}\n"
        f"📏 *Dimensiones:* {dimensiones}\n\n"
        f"📝 *Detalles del proyecto:*\n{mensaje}\n\n"
        f"🕒 {now_str}"
    )

    client_msg = (
        f"✨ *VITRALINA · Solicitud de Encargo #{codigo}*\n\n"
        f"Hola *{cliente}*, registramos tu solicitud de proyecto a medida.\n\n"
        f"• *Tipo de obra:* {tipo_proyecto}\n"
        f"• *Medidas de referencia:* {dimensiones}\n"
        f"• *Ubicación:* {ubicacion}\n\n"
        f"Nuestro taller revisará tu propuesta y te contactará por esta vía para orientarte en diseño, tiempos y cotización.\n\n"
        f"Gracias por confiar en *Vitralina*."
    )

    return seller_msg, client_msg


class BaileysWhatsAppService:
    def __init__(self, client: httpx.AsyncClient | None = None) -> None:
        self._client = client

    async def send_text(self, phone: str, message: str) -> tuple[bool, str | None]:
        settings = get_settings()
        if not settings.baileys_api_key:
            logger.warning("BAILEYS_API_KEY no configurada; omitiendo envío real a %s", phone)
            return False, "BAILEYS_API_KEY no configurada"

        url = f"{settings.baileys_api_url.rstrip('/')}/send"
        headers = {
            "x-api-key": settings.baileys_api_key,
            "Content-Type": "application/json",
        }
        payload = {"chatId": phone, "message": message}

        try:
            if self._client is not None:
                resp = await self._client.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=settings.baileys_timeout_seconds,
                )
            else:
                async with httpx.AsyncClient(timeout=settings.baileys_timeout_seconds) as temp_client:
                    resp = await temp_client.post(url, json=payload, headers=headers)

            if resp.status_code == 200:
                return True, None

            err = f"HTTP {resp.status_code}: {resp.text[:200]}"
            logger.error("Error enviando WhatsApp a %s -> %s", phone, err)
            return False, err
        except Exception as exc:
            err = f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__
            logger.exception("Excepción enviando WhatsApp a %s -> %s", phone, err)
            return False, err

    async def send_dual(
        self,
        *,
        seller_phone: str,
        seller_message: str,
        client_phone: str,
        client_message: str,
    ) -> tuple[bool, bool, str | None]:
        """
        Envía primero al vendedor y luego al cliente de forma secuencial,
        alineado con la cola FIFO de baileys-sales-api para evitar colisiones de timeout.
        """
        seller_norm = normalize_phone(seller_phone)
        seller_ok, seller_err = await self.send_text(seller_norm, seller_message)
        client_ok, client_err = await self.send_text(client_phone, client_message)

        errors = []
        if seller_err:
            errors.append(f"vendedor: {seller_err}")
        if client_err:
            errors.append(f"cliente: {client_err}")
        return seller_ok, client_ok, "; ".join(errors) if errors else None

    async def check_health(self) -> dict:
        settings = get_settings()
        url = f"{settings.baileys_api_url.rstrip('/')}/auth/qr/status"
        headers = {"x-api-key": settings.baileys_api_key}
        try:
            if self._client is not None:
                resp = await self._client.get(url, headers=headers, timeout=4.0)
            else:
                async with httpx.AsyncClient(timeout=4.0) as temp_client:
                    resp = await temp_client.get(url, headers=headers)
            if resp.status_code == 200:
                return {"ok": True, "status": resp.json()}
            return {"ok": False, "http_status": resp.status_code}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
