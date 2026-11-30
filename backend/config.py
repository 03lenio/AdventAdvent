"""Konfiguration des Backends.

Jeder Wert lässt sich per Umgebungsvariable überschreiben (siehe README).
Die Werte landen über ``app.config.from_object(Config)`` in ``app.config``
und werden im Code über ``current_app.config[...]`` gelesen.
"""

import os
import secrets
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT_DIR = Path(__file__).resolve().parent.parent


def _env_path(name: str, default: Path) -> Path:
    return Path(os.environ.get(name, default))


def _env_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, "1" if default else "0") == "1"


def _env_int(name: str) -> int | None:
    value = os.environ.get(name)
    return int(value) if value else None


class Config:
    # --- Pfade ---------------------------------------------------------------
    DB_PATH = _env_path("ADVENT_DB", PROJECT_DIR / "data" / "advent.db")

    # --- Admin-Login (hardcoded, per Umgebungsvariable änderbar) -------------
    ADMIN_USER = os.environ.get("ADVENT_ADMIN_USER", "admin")
    ADMIN_PASSWORD = os.environ.get("ADVENT_ADMIN_PASSWORD", "advent2026")

    # --- Kalender ------------------------------------------------------------
    TIMEZONE = ZoneInfo(os.environ.get("ADVENT_TZ", "Europe/Berlin"))
    YEAR = _env_int("ADVENT_YEAR")  # None = jeweils aktuelles Jahr
    UNLOCK_ALL = _env_bool("ADVENT_UNLOCK_ALL")  # alle Türchen offen (Testen)

    # --- Flask / Session -----------------------------------------------------
    SECRET_KEY = os.environ.get("ADVENT_SECRET_KEY")  # leer → Datei neben der DB
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


def load_secret_key(directory: Path) -> str:
    """Secret aus einer Datei lesen bzw. anlegen, damit es Neustarts übersteht."""
    key_file = directory / ".secret_key"
    if not key_file.exists():
        directory.mkdir(parents=True, exist_ok=True)
        key_file.write_text(secrets.token_hex(32))
    return key_file.read_text().strip()
