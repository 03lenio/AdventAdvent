"""Admin-Login über eine Session."""

import hmac

from flask import Blueprint, current_app, jsonify, session

from .utils import error, is_admin, json_body

bp = Blueprint("auth", __name__, url_prefix="/api")


@bp.get("/session")
def get_session():
    return jsonify(admin=is_admin())


@bp.post("/login")
def login():
    data = json_body()
    if not isinstance(data, dict):
        return error("bad_request", 400)
    cfg = current_app.config
    user_ok = hmac.compare_digest(str(data.get("username", "")), cfg["ADMIN_USER"])
    pw_ok = hmac.compare_digest(str(data.get("password", "")), cfg["ADMIN_PASSWORD"])
    if not (user_ok and pw_ok):
        return error("invalid_credentials", 401)
    session.clear()
    session["admin"] = True
    return jsonify(admin=True)


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(admin=False)
