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
        return {"ok": True, "status": {"status": "connected"}}


@pytest.fixture()
def client():
    with TestClient(app) as c:
        fake = FakeWA()
        app.state.wa_service = fake
        c.fake = fake
        yield c


# ==============================================================================
# 7 ORIGINAL TESTS (MUST REMAIN 100% COMPATIBLE)
# ==============================================================================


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
    # Restore availability for subsequent tests
    assert client.patch("/api/admin/productos/2/estado", json={"disponible": True}, headers=admin).status_code == 200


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


# ==============================================================================
# NEW TESTS: AUTH, PUBLIC CATALOG & TELEMETRY, FULL ADMIN PANEL
# ==============================================================================


def test_auth_login_me_logout_and_bearer_access(client):
    # Invalid password
    r = client.post("/api/admin/auth/login", json={"username": "admin", "password": "wrong"})
    assert r.status_code == 401

    # Invalid admin_key
    r = client.post("/api/admin/auth/login", json={"admin_key": "wrong-key"})
    assert r.status_code == 401

    # Valid username + password (seeded with ADMIN_API_KEY)
    r = client.post("/api/admin/auth/login", json={"username": "admin", "password": "test-admin"})
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["ok"] is True
    assert data["token"]
    assert data["user"]["username"] == "admin"
    assert data["user"]["rol"] == "owner"
    bearer = {"Authorization": f"Bearer {data['token']}"}

    # Verify /me and protected endpoint with Bearer
    me = client.get("/api/admin/auth/me", headers=bearer)
    assert me.status_code == 200
    assert me.json()["user"]["username"] == "admin"
    assert client.get("/api/admin/tickets", headers=bearer).status_code == 200

    # Logout revokes Bearer token
    lo = client.post("/api/admin/auth/logout", headers=bearer)
    assert lo.status_code == 200 and lo.json()["ok"] is True
    assert client.get("/api/admin/auth/me", headers=bearer).status_code == 401

    # Login via admin_key
    r2 = client.post("/api/admin/auth/login", json={"admin_key": "test-admin"})
    assert r2.status_code == 200
    assert r2.json()["token"]
    assert client.get("/api/admin/auth/me", headers={"Authorization": f"Bearer {r2.json()['token']}"}).status_code == 200


def test_public_productos_and_telemetry(client):
    r = client.get("/api/productos")
    assert r.status_code == 200
    body = r.json()
    assert body["total"] >= 12
    ids = [p["id"] for p in body["productos"]]
    assert ids == sorted(ids)

    # Telemetry events
    for ev in [
        {"event_type": "page_view", "path": "/", "session_id": "sess-1"},
        {"event_type": "product_view", "path": "/producto/1", "producto_id": 1, "session_id": "sess-1"},
        {"event_type": "add_to_cart", "path": "/producto/1", "producto_id": 1, "session_id": "sess-1"},
        {"event_type": "currency_switch", "path": "/", "session_id": "sess-2", "metadata": {"moneda": "CUP"}},
    ]:
        res = client.post("/api/telemetry", json=ev)
        assert res.status_code == 201 and res.json()["ok"] is True


def test_admin_productos_crud_and_sync(client):
    admin = {"x-admin-key": "test-admin"}

    # List with filter
    r = client.get("/api/admin/productos?categoria=Cristaler%C3%ADa", headers=admin)
    assert r.status_code == 200
    assert r.json()["total"] >= 1
    assert all(p["categoria"] == "Cristalería" for p in r.json()["productos"])

    # Create
    new_prod = {
        "nombre": "Vitral Sol Naciente",
        "categoria": "Vitrales",
        "subcategoria": "Ventanal",
        "precio_usd": 310.0,
        "descripcion": "Vitral artesanal en tonos ámbar y zafiro.",
        "dimensiones": "90 x 60 cm",
        "tecnica": "Emplomado tradicional",
        "disponible": True,
        "destacado": True,
        "stock": 2,
        "imagen": "/assets/vitralina/test.jpg",
        "imagen_secundaria": "",
    }
    cr = client.post("/api/admin/productos", json=new_prod, headers=admin)
    assert cr.status_code == 201, cr.text
    created = cr.json()["producto"]
    pid = created["id"]
    assert created["nombre"] == "Vitral Sol Naciente"
    assert created["destacado"] is True

    # Synced in productos_estado
    estado_map = client.get("/api/productos/estado").json()
    assert estado_map[str(pid)] is True

    # Update (PUT)
    updated_payload = {**new_prod, "nombre": "Vitral Sol Dorado", "precio_usd": 340.0, "disponible": False}
    up = client.put(f"/api/admin/productos/{pid}", json=updated_payload, headers=admin)
    assert up.status_code == 200
    assert up.json()["producto"]["nombre"] == "Vitral Sol Dorado"
    assert up.json()["producto"]["precio_usd"] == 340.0
    assert client.get("/api/productos/estado").json()[str(pid)] is False

    # Quick toggle back to True
    tg = client.patch(f"/api/admin/productos/{pid}/estado", json={"disponible": True}, headers=admin)
    assert tg.status_code == 200 and tg.json()["disponible"] is True
    assert client.get("/api/productos/estado").json()[str(pid)] is True

    # Delete (soft delete + removes from productos_estado)
    dl = client.delete(f"/api/admin/productos/{pid}", headers=admin)
    assert dl.status_code == 200 and dl.json()["ok"] is True
    assert str(pid) not in client.get("/api/productos/estado").json()
    pub_ids = [p["id"] for p in client.get("/api/productos").json()["productos"]]
    assert pid not in pub_ids


def test_admin_tickets_filters_notes_resend_and_delete(client):
    admin = {"x-admin-key": "test-admin"}

    # Create a dedicated ticket
    r = client.post(
        "/api/tickets",
        json={
            "ticket": "VL-9901",
            "cliente": "Carlos Ruiz",
            "telefono": "+53 53334455",
            "moneda": "USD",
            "origen": "compra_rapida",
            "items": [{"id": 3, "nombre": "Lámpara", "precio_usd": 165, "quantity": 1}],
        },
    )
    assert r.status_code == 201

    # Filter by q and moneda
    lst = client.get("/api/admin/tickets?moneda=USD&q=VL-9901", headers=admin)
    assert lst.status_code == 200
    assert lst.json()["total"] == 1
    assert lst.json()["tickets"][0]["codigo"] == "VL-9901"

    # Update status + notas_admin
    pt = client.patch(
        "/api/admin/tickets/VL-9901",
        json={"estado": "confirmado", "notas_admin": "Entrega coordinada el viernes"},
        headers=admin,
    )
    assert pt.status_code == 200
    assert pt.json()["estado"] == "confirmado"
    assert pt.json()["notas_admin"] == "Entrega coordinada el viernes"

    # Resend WA
    before_count = len(client.fake.sent)
    rs = client.post("/api/admin/tickets/VL-9901/reenviar-wa", headers=admin)
    assert rs.status_code == 200 and rs.json()["ok"] is True
    assert len(client.fake.sent) == before_count + 1

    # Delete
    dl = client.delete("/api/admin/tickets/VL-9901", headers=admin)
    assert dl.status_code == 200 and dl.json()["ok"] is True
    assert client.get("/api/admin/tickets?q=VL-9901", headers=admin).json()["total"] == 0


def test_admin_encargos_filters_notes_resend_and_delete(client):
    admin = {"x-admin-key": "test-admin"}

    r = client.post(
        "/api/encargos",
        json={
            "codigo": "ENC-8801",
            "cliente": "Elena Gomez",
            "telefono": "+53 54445566",
            "ubicacion": "Vedado, La Habana",
            "tipo_proyecto": "Puerta con vitral",
            "dimensiones": "210x90 cm",
            "mensaje": "Diseño floral en tonos azules",
        },
    )
    assert r.status_code == 201

    # Filter
    lst = client.get("/api/admin/encargos?estado=pendiente&q=ENC-8801", headers=admin)
    assert lst.status_code == 200 and lst.json()["total"] == 1

    # Update estado + notas_admin
    pt = client.patch(
        "/api/admin/encargos/ENC-8801",
        json={"estado": "en_proceso", "notas_admin": "Boceto enviado al cliente"},
        headers=admin,
    )
    assert pt.status_code == 200
    assert pt.json()["estado"] == "en_proceso"
    assert pt.json()["notas_admin"] == "Boceto enviado al cliente"

    # Resend WA
    before_count = len(client.fake.sent)
    rs = client.post("/api/admin/encargos/ENC-8801/reenviar-wa", headers=admin)
    assert rs.status_code == 200 and rs.json()["ok"] is True
    assert len(client.fake.sent) == before_count + 1

    # Delete
    dl = client.delete("/api/admin/encargos/ENC-8801", headers=admin)
    assert dl.status_code == 200 and dl.json()["ok"] is True
    assert client.get("/api/admin/encargos?q=ENC-8801", headers=admin).json()["total"] == 0


def test_admin_analytics_overview_trending_telemetry_audit(client):
    admin = {"x-admin-key": "test-admin"}

    ov = client.get("/api/admin/analytics/overview?days=30", headers=admin)
    assert ov.status_code == 200, ov.text
    data = ov.json()
    assert data["range_days"] == 30
    assert data["tasa_cup"] == 350
    assert len(data["sales_series"]) == 30
    for key in [
        "ingresos_usd",
        "ingresos_cup",
        "total_tickets",
        "tickets_completados",
        "tickets_pendientes",
        "tickets_cancelados",
        "ticket_promedio_usd",
        "total_encargos",
        "encargos_pendientes",
        "wa_delivery_rate",
        "total_visitas",
        "sesiones_unicas",
        "tasa_conversion_pct",
        "productos_activos",
        "productos_disponibles",
    ]:
        assert key in data["kpis"], f"Missing KPI key: {key}"
    assert data["kpis"]["total_visitas"] >= 1
    assert data["funnel"]["ticket_created"] >= 1
    assert data["wa_health"]["connected"] is True

    tr = client.get("/api/admin/analytics/trending?days=30", headers=admin)
    assert tr.status_code == 200
    trending = tr.json()["trending"]
    assert len(trending) >= 12
    prod1 = next(x for x in trending if x["producto_id"] == 1)
    assert prod1["unidades_vendidas"] >= 2
    assert prod1["vistas"] >= 1
    assert prod1["carritos"] >= 1
    assert prod1["trend_score"] > 0

    ev = client.get("/api/admin/telemetry/events?limit=50&event_type=product_view", headers=admin)
    assert ev.status_code == 200
    assert ev.json()["total"] >= 1
    assert all(e["event_type"] == "product_view" for e in ev.json()["events"])

    au = client.get("/api/admin/audit?limit=50", headers=admin)
    assert au.status_code == 200
    assert au.json()["total"] >= 1
    assert "details" in au.json()["logs"][0]


def test_admin_users_crud_and_last_owner_protection(client):
    admin = {"x-admin-key": "test-admin"}

    users = client.get("/api/admin/users", headers=admin).json()["users"]
    assert len(users) >= 1
    assert "password_hash" not in users[0]
    owner_id = users[0]["id"]

    # Cannot deactivate, demote, or delete last active owner
    assert client.patch(f"/api/admin/users/{owner_id}", json={"activo": False}, headers=admin).status_code == 400
    assert client.patch(f"/api/admin/users/{owner_id}", json={"rol": "operador"}, headers=admin).status_code == 400
    assert client.delete(f"/api/admin/users/{owner_id}", headers=admin).status_code == 400

    # Create operator
    cr = client.post(
        "/api/admin/users",
        json={
            "username": "operador1",
            "nombre": "Operador Taller",
            "email": "op@vitralia.cu",
            "rol": "operador",
            "password": "secret123",
        },
        headers=admin,
    )
    assert cr.status_code == 201
    op_id = cr.json()["user"]["id"]

    # Duplicate username -> 409
    dup = client.post(
        "/api/admin/users",
        json={
            "username": "operador1",
            "nombre": "Otro",
            "rol": "operador",
            "password": "secret123",
        },
        headers=admin,
    )
    assert dup.status_code == 409

    # Operator can login
    op_login = client.post("/api/admin/auth/login", json={"username": "operador1", "password": "secret123"})
    assert op_login.status_code == 200
    op_bearer = {"Authorization": f"Bearer {op_login.json()['token']}"}
    assert client.get("/api/admin/auth/me", headers=op_bearer).status_code == 200

    # Deactivate operator revokes active session
    deact = client.patch(f"/api/admin/users/{op_id}", json={"activo": False}, headers=admin)
    assert deact.status_code == 200 and deact.json()["user"]["activo"] is False
    assert client.get("/api/admin/auth/me", headers=op_bearer).status_code == 401

    # Delete operator
    dl = client.delete(f"/api/admin/users/{op_id}", headers=admin)
    assert dl.status_code == 200 and dl.json()["ok"] is True


def test_admin_clientes_and_config(client):
    admin = {"x-admin-key": "test-admin"}

    cl = client.get("/api/admin/clientes", headers=admin)
    assert cl.status_code == 200
    assert cl.json()["total"] >= 1
    ana = next(c for c in cl.json()["clientes"] if c["telefono_normalizado"] == "5352122630")
    assert ana["total_tickets"] >= 1
    assert ana["total_gastado_usd"] >= 240.0

    # Filter clientes
    cl_q = client.get("/api/admin/clientes?q=Ana", headers=admin)
    assert cl_q.status_code == 200 and cl_q.json()["total"] >= 1

    # Config GET & PATCH
    cfg = client.get("/api/admin/config", headers=admin)
    assert cfg.status_code == 200
    assert cfg.json()["tasa_cup"] == 350
    assert cfg.json()["seller_phone"] == "5359253999"

    up = client.patch(
        "/api/admin/config",
        json={"tasa_cup": 380, "horario_taller": "Lun-Vie 9-5", "aviso_banner": "Envíos a toda Cuba"},
        headers=admin,
    )
    assert up.status_code == 200
    assert up.json()["tasa_cup"] == 380
    assert up.json()["horario_taller"] == "Lun-Vie 9-5"
    assert up.json()["aviso_banner"] == "Envíos a toda Cuba"
    assert client.get("/api/config").json()["tasa_cup"] == 380

    # Restore tasa_cup
    client.patch("/api/admin/config", json={"tasa_cup": 350}, headers=admin)


def test_cors_preflight_allows_put_delete_and_authorization(client):
    r = client.options(
        "/api/admin/productos/1",
        headers={
            "Origin": "http://localhost:4321",
            "Access-Control-Request-Method": "PUT",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert r.status_code == 200
    allow_methods = r.headers.get("access-control-allow-methods", "")
    allow_headers = r.headers.get("access-control-allow-headers", "").lower()
    assert "PUT" in allow_methods and "DELETE" in allow_methods
    assert "authorization" in allow_headers


# ==============================================================================
# IMAGE UPLOAD, WEBP OPTIMIZATION & STATIC SERVING
# ==============================================================================


def _make_image_bytes(width: int, height: int, fmt: str = "PNG", color=(180, 120, 45)) -> bytes:
    import io
    from PIL import Image

    img = Image.new("RGB", (width, height), color=color)
    # Add some pixel variation so compression is realistic
    pixels = img.load()
    for x in range(0, width, 4):
        for y in range(0, height, 4):
            pixels[x, y] = ((x * 3) % 256, (y * 5) % 256, (x + y) % 256)
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def test_upload_image_webp_auto_and_fixed_aspect_and_static_serving(client):
    import io
    from pathlib import Path
    from PIL import Image
    from app.services.images import UPLOADS_DIR

    admin = {"x-admin-key": "test-admin"}
    created_files: list[Path] = []

    try:
        # 1. Requires authentication
        raw_png = _make_image_bytes(1600, 1000, fmt="PNG")
        unauth = client.post(
            "/api/admin/upload-image",
            files={"file": ("lamp.png", raw_png, "image/png")},
        )
        assert unauth.status_code == 401

        # 2. Upload with aspect_mode="auto" (1600x1000 -> ratio 1.6 clamped to max_ratio 1.45, max_dim 1200)
        r_auto = client.post(
            "/api/admin/upload-image",
            headers={
                **admin,
                "x-forwarded-proto": "https",
                "x-forwarded-host": "vitralina-api.72.62.96.82.nip.io",
            },
            data={"aspect_mode": "auto"},
            files={"file": ("vitral.png", raw_png, "image/png")},
        )
        assert r_auto.status_code == 200, r_auto.text
        body = r_auto.json()
        assert body["ok"] is True
        assert body["format"] == "webp"
        assert body["filename"].endswith(".webp")
        assert body["path"] == f"/uploads/{body['filename']}"
        assert body["url"] == f"https://vitralina-api.72.62.96.82.nip.io/uploads/{body['filename']}"
        assert max(body["width"], body["height"]) <= 1200
        assert 0.67 <= body["aspect_ratio"] <= 1.46
        assert body["size_bytes"] > 0
        created_files.append(UPLOADS_DIR / body["filename"])

        # Verify GET /uploads/<filename> returns 200 OK, real WebP, and immutable Cache-Control
        dl = client.get(body["path"])
        assert dl.status_code == 200
        assert "immutable" in dl.headers.get("cache-control", "")
        assert "max-age=31536000" in dl.headers.get("cache-control", "")
        with Image.open(io.BytesIO(dl.content)) as served_img:
            assert served_img.format == "WEBP"
            assert served_img.size == (body["width"], body["height"])

        # 3. Upload JPEG with aspect_mode="4:5" (exact 0.8 editorial ratio)
        raw_jpg = _make_image_bytes(1400, 1400, fmt="JPEG")
        r_45 = client.post(
            "/api/admin/upload-image",
            headers=admin,
            data={"aspect_mode": "4:5"},
            files={"file": ("editorial.jpg", raw_jpg, "image/jpeg")},
        )
        assert r_45.status_code == 200, r_45.text
        b45 = r_45.json()
        assert b45["format"] == "webp"
        assert b45["aspect_mode"] == "4:5"
        assert abs(b45["aspect_ratio"] - 0.8) < 0.01
        assert b45["width"] == 960 and b45["height"] == 1200
        created_files.append(UPLOADS_DIR / b45["filename"])

        # 4. Reject invalid / non-image files (400 / 415)
        bad_file = client.post(
            "/api/admin/upload-image",
            headers=admin,
            files={"file": ("not_an_image.txt", b"hello world not an image", "text/plain")},
        )
        assert bad_file.status_code in (400, 415)

        empty_file = client.post(
            "/api/admin/upload-image",
            headers=admin,
            files={"file": ("empty.png", b"", "image/png")},
        )
        assert empty_file.status_code == 400

        bad_aspect = client.post(
            "/api/admin/upload-image",
            headers=admin,
            data={"aspect_mode": "16:9"},
            files={"file": ("ok.png", raw_png, "image/png")},
        )
        assert bad_aspect.status_code == 400
    finally:
        for fpath in created_files:
            if fpath.exists():
                fpath.unlink()
