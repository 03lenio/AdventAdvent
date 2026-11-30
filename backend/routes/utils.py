"""Kleine Helfer, die mehrere Blueprints brauchen."""

from flask import jsonify, request, session

from .. import db
from ..advent import DAYS, advent_year, days_until, door_order, is_unlocked


def error(message: str, status: int, **extra):
    return jsonify(error=message, **extra), status


def json_body():
    """Nur echtes JSON annehmen – Formulare fremder Seiten können das nicht senden."""
    if not request.is_json:
        return None
    return request.get_json(silent=True)


def is_admin() -> bool:
    return bool(session.get("admin"))


# Öffentliche API und Admin-Testmodus (unlock_all=True) teilen sich diese Antworten.
def calendar_payload(unlock_all: bool = False):
    year = advent_year()
    return jsonify(
        year=year,
        doors=[
            {
                "day": d,
                "unlocked": unlock_all or is_unlocked(d),
                "daysUntil": days_until(d),
            }
            for d in door_order(year)
        ],
    )


def door_payload(day: int, unlock_all: bool = False):
    if day not in DAYS:
        return error("not_found", 404)
    if not (unlock_all or is_unlocked(day)):
        return error("locked", 403, daysUntil=days_until(day))
    reward = db.get_reward(day)
    if reward is None:
        return error("not_found", 404)
    return jsonify(reward)
