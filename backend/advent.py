"""Kalender-Logik: Welche Türchen sind offen, wie lange dauert es noch?"""

import random
from datetime import date, datetime

from flask import current_app

DAYS = range(1, 25)

# Bonus-Belohnungen hinter klickbaren Dingen im Hintergrund, ein neuer pro Tag (routes/public.py)
BONUS_KEYS = ("cabin", "gifts", "santa")  # Hüttentür, Geschenke, Weihnachtsmann


def today() -> date:
    return datetime.now(current_app.config["TIMEZONE"]).date()


def advent_year() -> int:
    return current_app.config["YEAR"] or today().year


def door_date(day: int) -> date:
    return date(advent_year(), 12, day)


def is_unlocked(day: int) -> bool:
    return current_app.config["UNLOCK_ALL"] or today() >= door_date(day)


def days_until(day: int) -> int:
    return max((door_date(day) - today()).days, 0)


def door_order(year: int) -> list[int]:
    """Gemischte, aber pro Jahr stabile Reihenfolge der Türchen."""
    order = list(DAYS)
    random.Random(year).shuffle(order)
    return order
