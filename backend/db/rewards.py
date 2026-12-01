"""Abfragen auf den Tabellen ``rewards`` (Inhalt hinter jedem Türchen) und ``bonuses``."""

import sqlite3
from collections.abc import Iterable
from datetime import date

from .connection import get_db

COLUMNS = "day, title, content, link"


def _to_dict(row: sqlite3.Row) -> dict:
    return {key: row[key] for key in row.keys()}


def get_reward(day: int) -> dict | None:
    row = (
        get_db()
        .execute(f"SELECT {COLUMNS} FROM rewards WHERE day = ?", (day,))
        .fetchone()
    )
    return _to_dict(row) if row else None


def list_rewards() -> list[dict]:
    rows = get_db().execute(f"SELECT {COLUMNS} FROM rewards ORDER BY day").fetchall()
    return [_to_dict(r) for r in rows]


def update_rewards(rewards: Iterable[dict], bonuses: dict[str, dict]) -> None:
    """Erwartet bereits bereinigte Dicts mit title, content, link; rewards zusätzlich mit day."""
    db = get_db()
    db.executemany(
        "UPDATE rewards SET title = :title, content = :content, link = :link "
        "WHERE day = :day",
        rewards,
    )
    db.executemany(
        "UPDATE bonuses SET title = :title, content = :content, link = :link "
        "WHERE key = :key",
        [{"key": key, **bonus} for key, bonus in bonuses.items()],
    )
    db.commit()


def get_bonus(key: str) -> dict | None:
    row = (
        get_db()
        .execute("SELECT title, content, link FROM bonuses WHERE key = ?", (key,))
        .fetchone()
    )
    return _to_dict(row) if row else None


def open_bonus(year: int, key: str, day: date) -> bool:
    """Bonus als geöffnet merken. False, wenn an ``day`` schon ein anderer Bonus geöffnet wurde.

    Ein bereits geöffneter Bonus bleibt offen (True). Die UNIQUE-Spalte ``opened_on``
    sorgt auch bei gleichzeitigen Anfragen für höchstens einen neuen Bonus pro Tag.
    """
    db = get_db()
    try:
        with db:
            db.execute(
                "INSERT INTO bonus_opens (year, key, opened_on) VALUES (?, ?, ?)",
                (year, key, day.isoformat()),
            )
        return True
    except sqlite3.IntegrityError:
        # Entweder ist genau dieser Bonus schon offen (ok) oder heute war ein anderer dran.
        row = db.execute(
            "SELECT 1 FROM bonus_opens WHERE year = ? AND key = ?", (year, key)
        ).fetchone()
        return row is not None


def list_bonuses() -> dict[str, dict]:
    rows = get_db().execute("SELECT key, title, content, link FROM bonuses").fetchall()
    return {row["key"]: {k: row[k] for k in ("title", "content", "link")} for row in rows}
