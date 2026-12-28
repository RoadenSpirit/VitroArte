from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import secrets
import sqlite3
from typing import Any, Iterator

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


def _ensure_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    cols = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def _initial_password_hash(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return f"pbkdf2_sha256$120000${salt}${dk.hex()}"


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

            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                categoria TEXT NOT NULL DEFAULT 'Lámparas',
                subcategoria TEXT NOT NULL DEFAULT '',
                precio_usd REAL NOT NULL DEFAULT 0,
                descripcion TEXT NOT NULL DEFAULT '',
                dimensiones TEXT NOT NULL DEFAULT '',
                tecnica TEXT NOT NULL DEFAULT '',
                disponible INTEGER NOT NULL DEFAULT 1,
                destacado INTEGER NOT NULL DEFAULT 0,
                stock INTEGER NOT NULL DEFAULT 1,
                imagen TEXT NOT NULL DEFAULT '',
                imagen_secundaria TEXT NOT NULL DEFAULT '',
                activo INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS admin_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                nombre TEXT NOT NULL,
                email TEXT NOT NULL DEFAULT '',
                rol TEXT NOT NULL DEFAULT 'operador',
                password_hash TEXT NOT NULL,
                activo INTEGER NOT NULL DEFAULT 1,
                last_login_at TEXT,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS admin_sessions (
                token TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                FOREIGN KEY (user_id) REFERENCES admin_users(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS telemetry_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                path TEXT NOT NULL DEFAULT '/',
                producto_id INTEGER,
                session_id TEXT NOT NULL DEFAULT '',
                metadata_json TEXT NOT NULL DEFAULT '{}',
                user_agent TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id TEXT NOT NULL,
                details_json TEXT NOT NULL DEFAULT '{}',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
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
                notas_admin TEXT NOT NULL DEFAULT '',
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
                notas_admin TEXT NOT NULL DEFAULT '',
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
            CREATE INDEX IF NOT EXISTS idx_telemetry_created ON telemetry_events(created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_telemetry_event_type ON telemetry_events(event_type);
            CREATE INDEX IF NOT EXISTS idx_telemetry_producto_id ON telemetry_events(producto_id);
            CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_log(created_at DESC);
            """
        )

        # Idempotent column migrations for existing DBs
        _ensure_column(conn, "tickets", "notas_admin", "TEXT NOT NULL DEFAULT ''")
        _ensure_column(conn, "encargos", "notas_admin", "TEXT NOT NULL DEFAULT ''")

        # Seed default config values if not present
        conn.execute(
            """
            INSERT OR IGNORE INTO configuracion (clave, valor)
            VALUES ('tasa_cup', ?)
            """,
            (str(settings.default_tasa_cup),),
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO configuracion (clave, valor)
            VALUES ('horario_taller', 'Lunes a Sábado, 9:00 AM - 6:00 PM')
            """
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO configuracion (clave, valor)
            VALUES ('aviso_banner', '')
            """
        )

        # Seed productos from src/data/productos.json if productos table is empty
        prod_count = conn.execute("SELECT COUNT(*) AS c FROM productos").fetchone()["c"]
        if prod_count == 0:
            # Preserve any existing availability overrides from productos_estado
            estado_rows = conn.execute(
                "SELECT producto_id, disponible, precio_usd FROM productos_estado"
            ).fetchall()
            estado_map = {int(r["producto_id"]): r for r in estado_rows}

            catalog_path = Path(__file__).resolve().parent.parent.parent / "src" / "data" / "productos.json"
            if catalog_path.exists():
                try:
                    productos = json.loads(catalog_path.read_text(encoding="utf-8"))
                    for prod in productos:
                        pid = int(prod["id"])
                        existing_estado = estado_map.get(pid)
                        disponible_val = (
                            int(existing_estado["disponible"])
                            if existing_estado is not None
                            else (1 if prod.get("disponible", True) else 0)
                        )
                        precio_val = (
                            float(existing_estado["precio_usd"])
                            if existing_estado is not None and float(existing_estado["precio_usd"]) > 0
                            else float(prod.get("precio_usd", 0))
                        )
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO productos (
                                id, nombre, categoria, subcategoria, precio_usd,
                                descripcion, dimensiones, tecnica, disponible,
                                destacado, stock, imagen, imagen_secundaria, activo
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
                            """,
                            (
                                pid,
                                str(prod["nombre"]),
                                str(prod.get("categoria", "Lámparas")),
                                str(prod.get("subcategoria", "")),
                                precio_val,
                                str(prod.get("descripcion", "")),
                                str(prod.get("dimensiones", "")),
                                str(prod.get("tecnica", "")),
                                disponible_val,
                                1 if prod.get("destacado", False) else 0,
                                int(prod.get("stock", 1 if disponible_val else 0)),
                                str(prod.get("imagen", "")),
                                str(prod.get("imagen_secundaria", "")),
                            ),
                        )
                        conn.execute(
                            """
                            INSERT OR IGNORE INTO productos_estado (producto_id, nombre, precio_usd, disponible)
                            VALUES (?, ?, ?, ?)
                            """,
                            (pid, str(prod["nombre"]), precio_val, disponible_val),
                        )
                except Exception:
                    pass

        # Seed initial admin user if table is empty
        admin_count = conn.execute("SELECT COUNT(*) AS c FROM admin_users").fetchone()["c"]
        if admin_count == 0:
            initial_pw = (settings.admin_api_key or "").strip() or "vitralia2026"
            conn.execute(
                """
                INSERT INTO admin_users (username, nombre, email, rol, password_hash, activo)
                VALUES ('admin', 'Administrador Vitralia', '', 'owner', ?, 1)
                """,
                (_initial_password_hash(initial_pw),),
            )


def get_config_value(conn: sqlite3.Connection, clave: str, default: str = "") -> str:
    row = conn.execute(
        "SELECT valor FROM configuracion WHERE clave = ?", (clave,)
    ).fetchone()
    if row is None:
        return default
    return str(row["valor"])


def set_config_value(conn: sqlite3.Connection, clave: str, valor: str) -> None:
    conn.execute(
        """
        INSERT INTO configuracion (clave, valor, updated_at)
        VALUES (?, ?, datetime('now'))
        ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor, updated_at = datetime('now')
        """,
        (clave, valor),
    )


def get_tasa_cup(conn: sqlite3.Connection) -> int:
    raw = get_config_value(conn, "tasa_cup", "")
    if raw:
        try:
            val = int(float(raw))
            if val > 0:
                return val
        except ValueError:
            pass
    return get_settings().default_tasa_cup


def sync_producto_estado(
    conn: sqlite3.Connection,
    *,
    producto_id: int,
    nombre: str,
    precio_usd: float,
    disponible: bool,
    activo: bool = True,
) -> None:
    if not activo:
        conn.execute("DELETE FROM productos_estado WHERE producto_id = ?", (producto_id,))
        return
    conn.execute(
        """
        INSERT INTO productos_estado (producto_id, nombre, precio_usd, disponible, updated_at)
        VALUES (?, ?, ?, ?, datetime('now'))
        ON CONFLICT(producto_id) DO UPDATE SET
            nombre = excluded.nombre,
            precio_usd = excluded.precio_usd,
            disponible = excluded.disponible,
            updated_at = datetime('now')
        """,
        (producto_id, nombre, float(precio_usd), 1 if disponible else 0),
    )


def serialize_producto(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": int(row["id"]),
        "nombre": str(row["nombre"]),
        "categoria": str(row["categoria"]),
        "subcategoria": str(row["subcategoria"] or ""),
        "precio_usd": float(row["precio_usd"]),
        "descripcion": str(row["descripcion"] or ""),
        "dimensiones": str(row["dimensiones"] or ""),
        "tecnica": str(row["tecnica"] or ""),
        "disponible": bool(row["disponible"]),
        "destacado": bool(row["destacado"]),
        "stock": int(row["stock"]),
        "imagen": str(row["imagen"] or ""),
        "imagen_secundaria": str(row["imagen_secundaria"] or ""),
        "activo": bool(row["activo"]),
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def log_audit(
    conn: sqlite3.Connection,
    *,
    actor: str,
    action: str,
    entity_type: str,
    entity_id: str,
    details: dict[str, Any] | None = None,
) -> None:
    conn.execute(
        """
        INSERT INTO audit_log (actor, action, entity_type, entity_id, details_json)
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            actor,
            action,
            entity_type,
            str(entity_id),
            json.dumps(details or {}, ensure_ascii=False),
        ),
    )


def record_telemetry(
    conn: sqlite3.Connection,
    *,
    event_type: str,
    path: str = "/",
    producto_id: int | None = None,
    session_id: str = "",
    metadata: dict[str, Any] | None = None,
    user_agent: str = "",
) -> None:
    conn.execute(
        """
        INSERT INTO telemetry_events (
            event_type, path, producto_id, session_id, metadata_json, user_agent
        ) VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            event_type[:64],
            (path or "/")[:255],
            producto_id,
            (session_id or "")[:120],
            json.dumps(metadata or {}, ensure_ascii=False),
            (user_agent or "")[:300],
        ),
    )
