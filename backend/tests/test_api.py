import os
import tempfile

import pytest
from fastapi.testclient import TestClient

_tmp = tempfile.mkdtemp()
os.environ["DB_PATH"] = os.path.join(_tmp, "test.db")
os.environ["ADMIN_API_KEY"] = "test-admin"
os.environ["SELLER_PHONE"] = "5359253999"
os.environ["BAILEYS_API_KEY"] = "dummy"

from app.main import app  # noqa: E402
from app.services.whatsapp import normalize_phone  # noqa: E402


class FakeWA:
    def __init__(self):
        self.sent = []

    async def send_dual(self, *, seller_phone, seller_message, client_phone, client_message):
        self.sent.append((seller_phone, seller_message, client_phone, client_message))
        return True, True, None

    async def check_health(self):
        return {"ok": True}


@pytest.fixture()
def client():
    with TestClient(app) as c:
        fake = FakeWA()
        app.state.wa_service = fake
        c.fake = fake
        yield c


def test_normalize_phone():
    assert normalize_phone("+53 5212 2630") == "5352122630"
    assert normalize_phone("52122630") == "5352122630"
    assert normalize_phone("0018095551234") == "18095551234"
    with pytest.raises(ValueError):
        normalize_phone("123")


def test_config_and_stock(client):
    r = client.get("/api/config")
    assert r.status_code == 200 and r.json()["tasa_cup"] == 350
    r = client.get("/api/productos/estado")
    assert r.status_code == 200 and r.json()["1"] is True


def test_ticket_flow_sends_to_seller_and_client(client):
    payload = {
        "ticket": "VL-1234",
        "cliente": "Ana Perez",
        "telefono": "+53 52122630",
        "moneda": "CUP",
        "origen": "carrito",
        "items": [{"id": 1, "nombre": "x", "precio_usd": 1, "quantity": 2}],
    }
    r = client.post("/api/tickets", json=payload)
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["ticket"] == "VL-1234"
    assert body["total_usd"] == 240.0  # precio oficial de catálogo (120 x 2), no el del cliente
    assert body["notificaciones"]["estado"] == "encolado"
    seller, smsg, cphone, cmsg = client.fake.sent[-1]
    assert seller == "5359253999" and cphone == "5352122630"
    assert "VL-1234" in smsg and "VL-1234" in cmsg
    admin_tickets = client.get("/api/admin/tickets", headers={"x-admin-key": "test-admin"}).json()["tickets"]
    t = next(x for x in admin_tickets if x["codigo"] == "VL-1234")
    assert t["wa_vendedor_enviado"] == 1 and t["wa_cliente_enviado"] == 1


def test_ticket_unavailable_product_conflict(client):
    admin = {"x-admin-key": "test-admin"}
    assert client.patch("/api/admin/productos/2/estado", json={"disponible": False}, headers=admin).status_code == 200
    r = client.post(
        "/api/tickets",
        json={"cliente": "Luis", "telefono": "52122630", "items": [{"id": 2, "nombre": "x", "precio_usd": 1}]},
    )
    assert r.status_code == 409


def test_invalid_phone_rejected(client):
    r = client.post(
        "/api/tickets",
        json={"cliente": "Luis", "telefono": "12345678901234567890", "items": [{"id": 1, "nombre": "x", "precio_usd": 1}]},
    )
    assert r.status_code in (422,)


def test_encargo_flow(client):
    r = client.post(
        "/api/encargos",
        json={"cliente": "Marta", "telefono": "+1 809 555 1234", "tipo_proyecto": "Vitral", "mensaje": "Arco 120x85"},
    )
    assert r.status_code == 201
    assert r.json()["notificaciones"]["estado"] == "encolado"
    admin_enc = client.get("/api/admin/encargos", headers={"x-admin-key": "test-admin"}).json()["encargos"]
    assert admin_enc[0]["wa_vendedor_enviado"] == 1 and admin_enc[0]["wa_cliente_enviado"] == 1


def test_admin_requires_key(client):
    assert client.get("/api/admin/tickets").status_code == 401
    assert client.get("/api/admin/tickets", headers={"x-admin-key": "test-admin"}).status_code == 200
