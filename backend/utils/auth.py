import base64
import hmac
import hashlib
import json
import time
from functools import wraps

from flask import current_app, g, request

from models import User
from utils.response import fail


def _sign(payload_b64: str, secret: str) -> str:
    return hmac.new(secret.encode(), payload_b64.encode(), hashlib.sha256).hexdigest()


def make_token(user: User) -> str:
    payload = {
        "uid": user.id,
        "username": user.username,
        "role": user.role,
        "exp": int(time.time()) + current_app.config["TOKEN_TTL_SECONDS"],
    }
    payload_b64 = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
    sig = _sign(payload_b64, current_app.config["SECRET_KEY"])
    return f"{payload_b64}.{sig}"


def parse_token(token: str):
    try:
        payload_b64, sig = token.split(".")
    except ValueError:
        return None
    expected = _sign(payload_b64, current_app.config["SECRET_KEY"])
    if not hmac.compare_digest(expected, sig):
        return None
    pad = "=" * (-len(payload_b64) % 4)
    try:
        payload = json.loads(base64.urlsafe_b64decode(payload_b64 + pad))
    except Exception:
        return None
    if int(payload.get("exp", 0)) < int(time.time()):
        return None
    return payload


def _get_user_from_request():
    auth = request.headers.get("Authorization", "")
    token = auth[7:] if auth.startswith("Bearer ") else auth
    if not token:
        return None
    payload = parse_token(token)
    if not payload:
        return None
    user = User.query.get(payload["uid"])
    return user


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user = _get_user_from_request()
        if not user:
            return fail("未登录或登录已过期", 401), 401
        g.current_user = user
        return view(*args, **kwargs)

    return wrapper


def role_required(*roles):
    def deco(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            user = _get_user_from_request()
            if not user:
                return fail("未登录或登录已过期", 401), 401
            if user.role not in roles:
                return fail("权限不足", 403), 403
            g.current_user = user
            return view(*args, **kwargs)

        return wrapper

    return deco
