"""Öffentliche API: Kalender und Türchen."""

from flask import Blueprint, current_app, jsonify

from .. import db
from ..advent import advent_year, today
from .utils import calendar_payload, door_payload, error, is_admin

bp = Blueprint("public", __name__)


@bp.get("/api/calendar")
def calendar():
    return calendar_payload()


@bp.get("/api/door/<int:day>")
def door(day: int):
    return door_payload(day)


# Bonus hinter Hüttentür, Geschenken oder Weihnachtsmann (BONUS_KEYS).
# Pro Tag lässt sich ein neuer Bonus öffnen; schon geöffnete bleiben jederzeit sichtbar.
# Eingeloggte Admins (und ADVENT_UNLOCK_ALL) sind ausgenommen und verbrauchen nichts.
@bp.get("/api/bonus/<key>")
def bonus(key: str):
    reward = db.get_bonus(key)
    if reward is None:
        return error("not_found", 404)
    if is_admin() or current_app.config["UNLOCK_ALL"]:
        return jsonify(reward)
    if not db.open_bonus(advent_year(), key, today()):
        return error("daily_limit", 403)
    return jsonify(reward)


@bp.get("/health")
def health():
    return "ok"
