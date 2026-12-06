"""Modul autentikasi lokal sederhana (Daftar, Masuk dengan Email/Username, & Akun Demo) untuk HeyPiko."""

from __future__ import annotations

import hashlib
import hmac
import json
import re
import secrets
from pathlib import Path
from typing import Any, Dict, List

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
USERS_FILE = DATA_DIR / "users.json"

DEMO_EMAIL = "demo@heypiko.id"
DEMO_USERNAME = "piko"
DEMO_PASSWORD = "heypiko123"
DEMO_NAME = "Teman Piko"

_USERNAME_RE = re.compile(r"^[a-zA-Z0-9_.-]{3,30}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _hash_password(password: str, salt: str) -> str:
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        120_000,
    )
    return digest.hex()


def _make_user_record(name: str, username: str, email: str, password: str, is_demo: bool = False) -> Dict[str, Any]:
    salt = secrets.token_hex(16)
    return {
        "name": name.strip(),
        "username": username.strip().lower(),
        "email": email.strip().lower(),
        "salt": salt,
        "password_hash": _hash_password(password, salt),
        "is_demo": is_demo,
    }


def _public_profile(record: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "name": record.get("name", "Teman Piko"),
        "username": record.get("username", "piko"),
        "email": record.get("email", DEMO_EMAIL),
        "is_demo": bool(record.get("is_demo", False)),
    }


def _save_users(users: List[Dict[str, Any]]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with USERS_FILE.open("w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)


def load_users() -> List[Dict[str, Any]]:
    """Memuat daftar akun dari data/users.json; otomatis menyiapkan akun demo jika belum ada."""
    users: List[Dict[str, Any]] = []
    if USERS_FILE.exists() and USERS_FILE.stat().st_size > 0:
        try:
            with USERS_FILE.open("r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, list):
                users = [u for u in loaded if isinstance(u, dict)]
        except (json.JSONDecodeError, OSError):
            users = []

    has_demo = any(
        u.get("email") == DEMO_EMAIL or u.get("username") == DEMO_USERNAME
        for u in users
    )
    if not has_demo:
        users.insert(0, _make_user_record(DEMO_NAME, DEMO_USERNAME, DEMO_EMAIL, DEMO_PASSWORD, is_demo=True))
        _save_users(users)

    return users


def register_user(name: str, username: str, email: str, password: str, confirm_password: str) -> Dict[str, Any]:
    """Mendaftarkan akun baru dengan validasi dasar dan penyimpanan password ter-hash."""
    clean_name = name.strip()
    clean_username = username.strip().lower()
    clean_email = email.strip().lower()

    if len(clean_name) < 2:
        raise ValueError("Nama panggilan minimal 2 karakter.")
    if not _USERNAME_RE.match(clean_username):
        raise ValueError("Username harus 3–30 karakter (huruf, angka, titik, garis bawah, atau strip).")
    if not _EMAIL_RE.match(clean_email):
        raise ValueError("Format email belum valid (contoh: nama@email.com).")
    if len(password) < 6:
        raise ValueError("Password minimal 6 karakter.")
    if password != confirm_password:
        raise ValueError("Konfirmasi password tidak cocok.")

    users = load_users()
    for existing in users:
        if existing.get("username") == clean_username:
            raise ValueError("Username ini sudah dipakai. Coba pilih username lain ya.")
        if existing.get("email") == clean_email:
            raise ValueError("Email ini sudah terdaftar. Silakan langsung masuk lewat tab Masuk.")

    record = _make_user_record(clean_name, clean_username, clean_email, password, is_demo=False)
    users.append(record)
    _save_users(users)
    return _public_profile(record)


def authenticate_user(identifier: str, password: str) -> Dict[str, Any]:
    """Memverifikasi login menggunakan email atau username dan password."""
    clean_id = identifier.strip().lower()
    if not clean_id or not password:
        raise ValueError("Isi email/username dan password terlebih dahulu.")

    users = load_users()
    matched = None
    for user in users:
        if user.get("email") == clean_id or user.get("username") == clean_id:
            matched = user
            break

    if not matched:
        raise ValueError("Akun tidak ditemukan. Periksa lagi email/username atau buat akun baru dulu ya.")

    expected_hash = matched.get("password_hash", "")
    salt = matched.get("salt", "")
    actual_hash = _hash_password(password, salt)
    if not hmac.compare_digest(actual_hash, expected_hash):
        raise ValueError("Password kurang tepat. Coba periksa lagi ya.")

    return _public_profile(matched)


def get_demo_user() -> Dict[str, Any]:
    """Mengembalikan profil akun demo siap pakai untuk masuk cepat."""
    users = load_users()
    for user in users:
        if user.get("email") == DEMO_EMAIL or user.get("username") == DEMO_USERNAME:
            return _public_profile(user)
    return {"name": DEMO_NAME, "username": DEMO_USERNAME, "email": DEMO_EMAIL, "is_demo": True}
