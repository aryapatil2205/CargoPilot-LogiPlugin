
import sqlite3
import hashlib
import secrets
import hmac
import base64
import json
import os

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, EmailStr

router = APIRouter(prefix="/auth", tags=["Authentication"])

DB_PATH = os.path.join(os.path.dirname(__file__), "users.db")

SECRET_KEY = os.getenv(
    "CARGOPILOT_SECRET",
    "change-this-to-a-long-random-secret-before-deployment"
)

security = HTTPBearer()


# ---------- DATABASE ----------

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            company TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


create_table()


# ---------- PASSWORD HASHING ----------

def hash_password(password):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    return salt + ":" + hashed


def verify_password(password, stored_hash):
    salt, old_hash = stored_hash.split(":")

    new_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()

    return hmac.compare_digest(new_hash, old_hash)


# ---------- JWT TOKEN ----------

def encode_token(payload):
    header = {
        "alg": "HS256",
        "typ": "JWT"
    }

    def encode(data):
        raw = json.dumps(
            data, separators=(",", ":")
        ).encode()

        return base64.urlsafe_b64encode(
            raw
        ).rstrip(b"=").decode()

    first = encode(header)
    second = encode(payload)

    message = f"{first}.{second}"

    signature = hmac.new(
        SECRET_KEY.encode(),
        message.encode(),
        hashlib.sha256
    ).digest()

    third = base64.urlsafe_b64encode(
        signature
    ).rstrip(b"=").decode()

    return f"{message}.{third}"


def decode_token(token):
    try:
        first, second, third = token.split(".")

        message = f"{first}.{second}"

        expected = hmac.new(
            SECRET_KEY.encode(),
            message.encode(),
            hashlib.sha256
        ).digest()

        actual = base64.urlsafe_b64decode(
            third + "=" * (-len(third) % 4)
        )

        if not hmac.compare_digest(expected, actual):
            raise ValueError("Invalid signature")

        payload = json.loads(
            base64.urlsafe_b64decode(
                second + "=" * (-len(second) % 4)
            )
        )

        if payload["exp"] < datetime.now(timezone.utc).timestamp():
            raise ValueError("Token expired")

        return payload

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )


# ---------- REQUEST MODELS ----------

class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    company: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ---------- REGISTER API ----------

@router.post("/register")
def register(user: RegisterRequest):

    conn = get_db()

    try:
        conn.execute("""
            INSERT INTO users
            (name, email, company, password_hash)
            VALUES (?, ?, ?, ?)
        """, (
            user.name.strip(),
            str(user.email).lower(),
            user.company.strip(),
            hash_password(user.password)
        ))

        conn.commit()

        return {
            "message": "Registration successful",
            "email": str(user.email).lower()
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    finally:
        conn.close()


# ---------- LOGIN API ----------

@router.post("/login")
def login(user: LoginRequest):

    conn = get_db()

    try:
        account = conn.execute("""
            SELECT * FROM users WHERE email = ?
        """, (str(user.email).lower(),)).fetchone()

    finally:
        conn.close()

    if not account or not verify_password(
        user.password, account["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    payload = {
        "sub": str(account["id"]),
        "exp": (
            datetime.now(timezone.utc) +
            timedelta(hours=8)
        ).timestamp()
    }

    token = encode_token(payload)

    return {
        "message": "Login successful",
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": account["id"],
            "name": account["name"],
            "email": account["email"],
            "company": account["company"]
        }
    }


# ---------- CURRENT USER API ----------

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    payload = decode_token(credentials.credentials)

    conn = get_db()

    try:
        user = conn.execute("""
            SELECT id, name, email, company
            FROM users WHERE id = ?
        """, (int(payload["sub"]),)).fetchone()

    finally:
        conn.close()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return dict(user)


@router.get("/me")
def current_user(user=Depends(get_current_user)):
    return {
        "authenticated": True,
        "user": user
    }
