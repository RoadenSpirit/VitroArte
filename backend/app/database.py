from contextlib import contextmanager
import json
from pathlib import Path
import sqlite3
from typing import Iterator

from .config import get_settings


def _connect() -> sqlite3.Connection:
    settings = get_settings()
    conn = sqlite3.connect(str(settings.resolved_db_path), timeout=15.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


@contextmanager
def get_db() -> Iterator[sqlite3.Connection]:
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    settings = get_settings()
    with get_db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS configuracion (
                clave TEXT PRIMARY KEY,
                valor TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS productos_estado (
                producto_id INTEGER PRIMARY KEY,
                nombre TEXT NOT NULL,
                precio_usd REAL NOT NULL DEFAULT 0,
                disponible INTEGER NOT NULL DEFAULT 1,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL UNIQUE,
                cliente TEXT NOT NULL,
                telefono_raw TEXT NOT NULL,
                telefono_normalizado TEXT NOT NULL,
                moneda TEXT NOT NULL DEFAULT 'USD',
                tasa_cup INTEGER NOT NULL DEFAULT 350,
                total_usd REAL NOT NULL,
                total_formateado TEXT NOT NULL,
                origen TEXT NOT NULL DEFAULT 'carrito',
                estado TEXT NOT NULL DEFAULT 'pendiente',
                wa_vendedor_enviado INTEGER NOT NULL DEFAULT 0,
                wa_cliente_enviado INTEGER NOT NULL DEFAULT 0,
                wa_error TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS ticket_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER NOT NULL,
                producto_id INTEGER NOT NULL,
                nombre TEXT NOT NULL,
                precio_usd REAL NOT NULL,
                cantidad INTEGER NOT NULL DEFAULT 1,
                subtotal_usd REAL NOT NULL,
                FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS encargos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT NOT NULL UNIQUE,
                cliente TEXT NOT NULL,
                telefono_raw TEXT NOT NULL,
                telefono_normalizado TEXT NOT NULL,
                ubicacion TEXT NOT NULL DEFAULT 'No especificada',
                tipo_proyecto TEXT NOT NULL,
                dimensiones TEXT NOT NULL DEFAULT 'A coordinar',
                mensaje TEXT NOT NULL,
                estado TEXT NOT NULL DEFAULT 'pendiente',
                wa_vendedor_enviado INTEGER NOT NULL DEFAULT 0,
                wa_cliente_enviado INTEGER NOT NULL DEFAULT 0,
                wa_error TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE INDEX IF NOT EXISTS idx_tickets_codigo ON tickets(codigo);
            CREATE INDEX IF NOT EXISTS idx_tickets_created ON tickets(created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_encargos_codigo ON encargos(codigo);
            CREATE INDEX IF NOT EXISTS idx_encargos_created ON encargos(created_at DESC);
            """
        )

        # Seed default tasa_cup if not present
        conn.execute(
            """
            INSERT OR IGNORE INTO configuracion (clave, valor)
            VALUES ('tasa_cup', ?)
            """,
            (str(settings.default_tasa_cup),),
        )

        # Seed productos_estado from src/data/productos.json if available
        catalog_path = Path(__file__).resolve().parent.parent.parent / "src" / "data" / "productos.json"
        if catalog_path.exists():
            try:
                productos = json.loads(catalog_path.read_text(encoding="utf-8"))
                for prod in productos:
                    conn.execute(
                        """
                        INSERT OR IGNORE INTO productos_estado (producto_id, nombre, precio_usd, disponible)
                        VALUES (?, ?, ?, ?)
                        """,
                        (
                            int(prod["id"]),
                            str(prod["nombre"]),
                            float(prod.get("precio_usd", 0)),
                            1 if prod.get("disponible", True) else 0,
                        ),
                    )
            except Exception:
                pass


def get_tasa_cup(conn: sqlite3.Connection) -> int:
    row = conn.execute(
        "SELECT valor FROM configuracion WHERE clave = 'tasa_cup'"
    ).fetchone()
    if row:
        try:
            val = int(float(row["valor"]))
            if val > 0:
                return val
        except ValueError:
            pass
    return get_settings().default_tasa_cup
