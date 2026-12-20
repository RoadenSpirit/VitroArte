# Vitralina API (FastAPI + SQLite + Baileys)

```bash
cd backend
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
cp .env.example .env      # completar BAILEYS_API_KEY, ADMIN_API_KEY, SELLER_PHONE
.venv/bin/pytest -q       # tests (WhatsApp simulado)
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8010
```

## Endpoints
| Método | Ruta | Uso |
|---|---|---|
| GET | `/api/health` | Estado + conexión con Baileys |
| GET | `/api/config` | `tasa_cup` |
| GET | `/api/productos/estado` | `{id: disponible}` |
| POST | `/api/tickets` | Pedido → guarda y envía ticket al vendedor y al cliente |
| POST | `/api/encargos` | Encargo a medida → mismo doble envío |
| * | `/api/admin/*` | Header `x-admin-key`: tickets, encargos, stock, tasa |

Docs interactivas: `/docs`. Los precios se recalculan en el servidor desde `productos_estado`; el cliente nunca fija el total.
