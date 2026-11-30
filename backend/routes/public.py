"""Öffentliche API: Kalender und Türchen."""

from flask import Blueprint, jsonify

from .. import db
from .utils import calendar_payload, door_payload, error

bp = Blueprint("public", __name__)


@bp.get("/api/calendar")
def calendar():
    return calendar_payload()


@bp.get("/api/door/<int:day>")
def door(day: int):
    return door_payload(day)


# Bonus hinter Hüttentür, Geschenken oder Weihnachtsmann (BONUS_KEYS): jederzeit offen.
@bp.get("/api/bonus/<key>")
def bonus(key: str):
    reward = db.get_bonus(key)
    return jsonify(reward) if reward else error("not_found", 404)


@bp.get("/health")
def health():
    return "ok"
