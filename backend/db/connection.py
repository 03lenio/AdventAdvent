"""Verbindungsverwaltung und Schema."""

import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, current_app, g

from ..advent import BONUS_KEYS, DAYS

SCHEMA = """
CREATE TABLE IF NOT EXISTS rewards (
    day     INTEGER PRIMARY KEY CHECK (day BETWEEN 1 AND 24),
    title   TEXT NOT NULL DEFAULT '',
    content TEXT NOT NULL DEFAULT '',
    link    TEXT NOT NULL DEFAULT ''
);

-- Bonus-Belohnungen im Hintergrund: eine Zeile je BONUS_KEYS-Eintrag.
CREATE TABLE IF NOT EXISTS bonuses (
    key     TEXT PRIMARY KEY,
    title   TEXT NOT NULL DEFAULT '',
    content TEXT NOT NULL DEFAULT '',
    link    TEXT NOT NULL DEFAULT ''
);

-- Welcher Bonus wann geöffnet wurde. UNIQUE(opened_on) → höchstens ein neuer Bonus pro Tag.
CREATE TABLE IF NOT EXISTS bonus_opens (
    year      INTEGER NOT NULL,
    key       TEXT NOT NULL,
    opened_on TEXT NOT NULL UNIQUE,
    PRIMARY KEY (year, key)
);
"""


def get_db() -> sqlite3.Connection:
    """Eine Verbindung pro Request, wird beim Teardown geschlossen."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DB_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_exc: BaseException | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(db_path: Path) -> None:
    """Tabellen anlegen und für jeden Tag und jeden Bonus eine (leere) Zeile sicherstellen."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as db, db:
        db.executescript(SCHEMA)
        db.executemany(
            "INSERT OR IGNORE INTO rewards (day) VALUES (?)", [(d,) for d in DAYS]
        )
        db.executemany(
            "INSERT OR IGNORE INTO bonuses (key) VALUES (?)", [(k,) for k in BONUS_KEYS]
        )
        _migrate_single_bonus(db)


def _migrate_single_bonus(db: sqlite3.Connection) -> None:
    """Eine frühere Version kannte nur den Bonus der Hüttentür (Tabelle ``bonus``) → übernehmen."""
    exists = db.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'bonus'"
    ).fetchone()
    if exists:
        db.execute(
            "UPDATE bonuses SET title = b.title, content = b.content, link = b.link "
            "FROM bonus AS b WHERE bonuses.key = 'cabin' AND b.id = 1"
        )
        db.execute("DROP TABLE bonus")


def init_app(app: Flask) -> None:
    init_db(app.config["DB_PATH"])
    app.teardown_appcontext(close_db)
