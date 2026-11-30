"""HTTP-Endpunkte, aufgeteilt in Blueprints.

    public.py    Kalender, Türchen, Healthcheck
    auth.py      Login, Logout, Session
    admin.py     Inhalte pflegen + Testmodus (nur eingeloggt)

Das Frontend liefert nginx aus, nicht Flask (siehe frontend/nginx.conf).
"""

from flask import Flask

from . import admin, auth, public
from .utils import error


def api_not_found(_rest: str):
    return error("not_found", 404)


def register(app: Flask) -> None:
    for module in (public, auth, admin):
        app.register_blueprint(module.bp)
    # Unbekannte /api-Pfade (auch mit falscher Methode) als JSON-404 beantworten.
    app.add_url_rule(
        "/api/<path:_rest>",
        "api_not_found",
        api_not_found,
        methods=["GET", "POST", "PUT", "DELETE"],
    )
