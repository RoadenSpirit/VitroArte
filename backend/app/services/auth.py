from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from typing import Any

from fastapi import Header, HTTPException

from ..config import get_settings
from ..database import get_db

PBKDF2_ITERATIONS = 120_000
SESSION_TTL_HOURS = 24


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PBKDF2_ITERATIONS,
    )
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt}${dk.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        scheme, iter_str, salt, expected_hex = stored_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        iterations = int(iter_str)
    except Exception:
        return False
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    )
    return hmac.compare_digest(dk.hex(), expected_hex)


def serialize_user(row: Any) -> dict[str, Any]:
    return {
        "id": int(row["id"]),
        "username": str(row["username"]),
        "nombre": str(row["nombre"]),
        "email": str(row["email"] or ""),
        "rol": str(row["rol"]),
        "activo": bool(row["activo"]),
        "last_login_at": row["last_login_at"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def create_session(conn, user_id: int) -> tuple[str, str]:
    token = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=SESSION_TTL_HOURS)
    expires_str = expires.strftime("%Y-%m-%d %H:%M:%S")
    now_str = now.strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        """
        INSERT INTO admin_sessions (token, user_id, expires_at, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (token, user_id, expires_str, now_str),
    )
    conn.execute(
        """
        UPDATE admin_users
        SET last_login_at = ?, updated_at = datetime('now')
        WHERE id = ?
        """,
        (now_str, user_id),
    )
    return token, expires_str


def revoke_session(conn, token: str) -> None:
    conn.execute("DELETE FROM admin_sessions WHERE token = ?", (token,))


def get_current_admin(
    authorization: str = Header(default=""),
    x_admin_key: str = Header(default=""),
) -> dict[str, Any]:
    # 1. Try Bearer session token
    auth_header = (authorization or "").strip()
    if auth_header.lower().startswith("bearer "):
        token = auth_header[7:].strip()
        if token:
            with get_db() as conn:
                row = conn.execute(
                    """
                    SELECT u.id, u.username, u.nombre, u.email, u.rol, u.activo,
                           u.last_login_at, u.created_at, u.updated_at, s.expires_at
                    FROM admin_sessions s
                    JOIN admin_users u ON u.id = s.user_id
                    WHERE s.token = ?
                      AND u.activo = 1
                      AND s.expires_at > datetime('now')
                    """,
                    (token,),
                ).fetchone()
            if row is not None:
                user = serialize_user(row)
                user["auth_type"] = "bearer"
                user["token"] = token
                return user

    # 2. Try x-admin-key header (backward compatibility for scripts/tests)
    expected = get_settings().admin_api_key
    if expected and x_admin_key and hmac.compare_digest(x_admin_key, expected):
        with get_db() as conn:
            row = conn.execute(
                """
                SELECT id, username, nombre, email, rol, activo,
                       last_login_at, created_at, updated_at
                FROM admin_users
                WHERE activo = 1
                ORDER BY CASE WHEN rol = 'owner' THEN 0 ELSE 1 END, id ASC
                LIMIT 1
                """
            ).fetchone()
        if row is not None:
            user = serialize_user(row)
        else:
            user = {
                "id": 0,
                "username": "admin",
                "nombre": "Administrador Vitralia",
                "email": "",
                "rol": "owner",
                "activo": True,
                "last_login_at": None,
                "created_at": None,
                "updated_at": None,
            }
        user["auth_type"] = "api_key"
        user["token"] = None
        return user

    raise HTTPException(status_code=401, detail="Unauthorized admin credentials")
