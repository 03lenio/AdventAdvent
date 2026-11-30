"""Admin-API: Inhalte pflegen und Kalender im Testmodus ansehen.

Jeder Endpunkt hier erfordert eine Admin-Session (siehe ``require_admin``).
"""

from flask import Blueprint, jsonify

from .. import db
from ..advent import BONUS_KEYS, DAYS, advent_year, is_unlocked
from .utils import calendar_payload, door_payload, error, is_admin, json_body

bp = Blueprint("admin", __name__, url_prefix="/api/admin")

MAX_TITLE, MAX_CONTENT, MAX_LINK = 200, 5000, 2000


@bp.before_request
def require_admin():
    if not is_admin():
        return error("unauthorized", 401)


def clean_text(value, limit: int) -> str:
    return str(value or "").strip()[:limit]


def safe_link(value) -> str:
    link = clean_text(value, MAX_LINK)
    return link if link.startswith(("http://", "https://")) else ""


def clean_reward(item: dict) -> dict:
    return {
        "title": clean_text(item.get("title"), MAX_TITLE),
        "content": clean_text(item.get("content"), MAX_CONTENT),
        "link": safe_link(item.get("link")),
    }


# Testmodus: derselbe Kalender, aber jedes Türchen ist offen.
@bp.get("/calendar")
def calendar():
    return calendar_payload(unlock_all=True)


@bp.get("/door/<int:day>")
def door(day: int):
    return door_payload(day, unlock_all=True)


@bp.get("/rewards")
def get_rewards():
    return jsonify(
        year=advent_year(),
        rewards=[
            {**r, "unlocked": is_unlocked(r["day"])} for r in db.list_rewards()
        ],
        bonuses=db.list_bonuses(),
    )


@bp.put("/rewards")
def save_rewards():
    """Erwartet ``{"rewards": [{day, title, content, link}, …], "bonuses": {key: {title, content, link}}}``."""
    data = json_body()
    if not isinstance(data, dict):
        return error("bad_request", 400)
    rewards, bonuses = data.get("rewards"), data.get("bonuses")
    if not isinstance(rewards, list) or not isinstance(bonuses, dict):
        return error("bad_request", 400)
    cleaned = []
    for item in rewards:
        if not isinstance(item, dict) or item.get("day") not in DAYS:
            return error("bad_request", 400)
        cleaned.append({"day": item["day"], **clean_reward(item)})
    if any(key not in BONUS_KEYS or not isinstance(b, dict) for key, b in bonuses.items()):
        return error("bad_request", 400)
    db.update_rewards(cleaned, {key: clean_reward(b) for key, b in bonuses.items()})
    return get_rewards()
