"""Adventskalender-Backend: JSON-API mit Flask + SQLite.

- 24 Türchen, jedes öffnet sich ab dem jeweiligen Dezembertag.
- Inhalte (Rewards) liegen in SQLite und werden im Admin-Panel gepflegt.
- Admin-Login ist hardcoded (per Umgebungsvariable überschreibbar).
- Welche Türchen schon geöffnet wurden, speichert der Browser (localStorage).
- Das Frontend liefert nginx aus (frontend/Dockerfile), Flask ist reine API.

Aufbau:
    config.py   Konfiguration (Umgebungsvariablen)
    advent.py   Kalender-Logik (welches Türchen ist offen?)
    db/         SQLite-Verbindung und Abfragen
    routes/     HTTP-Endpunkte als Blueprints
    app.py      Einstiegspunkt für gunicorn / Dev-Server
"""

from flask import Flask

from . import db, routes
from .config import Config, load_secret_key


def create_app(overrides: dict | None = None) -> Flask:
    """App-Factory. ``overrides`` ersetzt einzelne Config-Werte (z. B. in Tests)."""
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)
    if overrides:
        app.config.update(overrides)
    if not app.config["SECRET_KEY"]:
        app.config["SECRET_KEY"] = load_secret_key(app.config["DB_PATH"].parent)

    db.init_app(app)
    routes.register(app)
    return app
