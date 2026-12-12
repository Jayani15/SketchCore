import hashlib
import hmac
import ipaddress
import re
import uuid
from typing import Dict, Any, Optional
from app.database.session import get_db
from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token, decode_access_token

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _create_user_account(email: Any, password: Any, full_name: Any, role: str) -> Dict[str, Any]:
    if not isinstance(email, str) or not isinstance(password, str) or not isinstance(full_name, str):
        return {"success": False, "error": "Enter a valid name, email and password.", "status_code": 422}

    normalized_email = email.strip().lower()
    normalized_name = full_name.strip()
    if len(normalized_email) > 254 or not EMAIL_PATTERN.fullmatch(normalized_email):
        return {"success": False, "error": "Enter a valid email address.", "status_code": 422}
    if not normalized_name or len(normalized_name) > 100:
        return {"success": False, "error": "Name must be between 1 and 100 characters.", "status_code": 422}
    if len(password) < 8 or len(password) > 128:
        return {"success": False, "error": "Password must be between 8 and 128 characters.", "status_code": 422}

    user_id = str(uuid.uuid4())
    with get_db() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE lower(email) = ?;",
            (normalized_email,),
        ).fetchone()
        if existing:
            return {"success": False, "error": "An account with this email already exists.", "status_code": 409}
        result = conn.execute(
            """
            INSERT INTO users (id, email, hashed_password, full_name, role, is_active)
            VALUES (?, ?, ?, ?, ?, 1)
            ON CONFLICT(email) DO NOTHING;
            """,
            (user_id, normalized_email, hash_password(password), normalized_name, role),
        )
        if result.rowcount == 0:
            return {"success": False, "error": "An account with this email already exists.", "status_code": 409}

    return {
        "success": True,
        "data": {
            "id": user_id,
            "email": normalized_email,
            "name": normalized_name,
            "role": role,
        },
    }


def create_student_account(email: Any, password: Any, full_name: Any) -> Dict[str, Any]:
    return _create_user_account(email, password, full_name, "student")


def create_admin_account(email: Any, password: Any, full_name: Any) -> Dict[str, Any]:
    return _create_user_account(email, password, full_name, "admin")


def _registration_rate_limited(client_ip: str) -> bool:
    address_digest = hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        client_ip.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    with get_db() as conn:
        conn.execute("BEGIN IMMEDIATE;")
        conn.execute(
            "DELETE FROM registration_attempts WHERE created_at < datetime('now', '-24 hours');"
        )
        attempt_count = conn.execute(
            """
            SELECT COUNT(*) AS count FROM registration_attempts
            WHERE address_digest = ? AND created_at >= datetime('now', '-1 hour');
            """,
            (address_digest,),
        ).fetchone()["count"]
        if attempt_count >= settings.REGISTRATION_LIMIT_PER_HOUR:
            return True
        conn.execute(
            "INSERT INTO registration_attempts (address_digest) VALUES (?);",
            (address_digest,),
        )
    return False


def _resolve_client_ip(remote_ip: str, forwarded_for: Optional[str]) -> str:
    if settings.TRUST_PROXY_HEADERS and forwarded_for:
        candidate = forwarded_for.split(",", 1)[0].strip()
        try:
            return str(ipaddress.ip_address(candidate))
        except ValueError:
            pass
    return remote_ip


def register_student(
    email: Any,
    password: Any,
    full_name: Any,
    client_ip: Optional[str] = None,
    forwarded_for: Optional[str] = None,
) -> Dict[str, Any]:
    if not settings.ALLOW_PUBLIC_REGISTRATION:
        return {"success": False, "error": "Student registration is currently disabled.", "status_code": 403}
    if client_ip and _registration_rate_limited(_resolve_client_ip(client_ip, forwarded_for)):
        return {
            "success": False,
            "error": "Too many registration attempts. Please try again later.",
            "status_code": 429,
        }

    result = create_student_account(email, password, full_name)
    if not result.get("success"):
        return result

    user = result["data"]
    token = create_access_token({
        "sub": user["id"],
        "email": user["email"],
        "role": user["role"],
        "name": user["name"],
    })
    return {
        "success": True,
        "data": {
            "access_token": token,
            "token_type": "bearer",
            "user": user,
        },
    }

def login_user(email: str, password: str) -> Dict[str, Any]:
    if not isinstance(email, str) or not isinstance(password, str):
        return {"success": False, "error": "Invalid email or password"}
    normalized_email = email.strip().lower()
    with get_db() as conn:
        user = conn.execute(
            "SELECT * FROM users WHERE lower(email) = ? AND is_active = 1;",
            (normalized_email,),
        ).fetchone()
        if not user or not verify_password(password, user["hashed_password"]):
            return {"success": False, "error": "Invalid email or password"}
        if not user["hashed_password"].startswith("pbkdf2_sha256$"):
            conn.execute(
                "UPDATE users SET hashed_password = ? WHERE id = ?;",
                (hash_password(password), user["id"]),
            )
        
        token = create_access_token({
            "sub": user["id"],
            "email": user["email"],
            "role": user["role"],
            "name": user["full_name"]
        })

        return {
            "success": True,
            "data": {
                "access_token": token,
                "token_type": "bearer",
                "user": {
                    "id": user["id"],
                    "email": user["email"],
                    "name": user["full_name"],
                    "role": user["role"]
                }
            }
        }

def get_current_user_from_token(token: str) -> Optional[Dict[str, Any]]:
    payload = decode_access_token(token)
    if not payload:
        return None
    with get_db() as conn:
        user = conn.execute(
            "SELECT id, email, full_name, role, is_active FROM users WHERE id = ?;",
            (payload.get("sub"),),
        ).fetchone()
        return user if user and user["is_active"] else None
