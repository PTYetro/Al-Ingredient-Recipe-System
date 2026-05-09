from flask import Blueprint, g, request

from models import db, User
from utils.auth import make_token, login_required
from utils.response import ok, fail

bp = Blueprint("auth", __name__)


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return fail("用户名和密码不能为空")
    user = User.query.filter_by(username=username).first()
    if not user or user.password != password:
        return fail("用户名或密码错误", 401), 401
    token = make_token(user)
    return ok({"token": token, "user": user.to_dict()})


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    role = data.get("role") or "user"
    if role not in {"user", "nutritionist"}:
        role = "user"
    if not username or not password:
        return fail("用户名和密码不能为空")
    if len(password) < 6:
        return fail("密码至少6位")
    if User.query.filter_by(username=username).first():
        return fail("用户名已存在")
    user = User(username=username, password=password, role=role,
                nickname=data.get("nickname") or username)
    db.session.add(user)
    db.session.commit()
    token = make_token(user)
    return ok({"token": token, "user": user.to_dict()}, "注册成功")


@bp.get("/me")
@login_required
def me():
    return ok(g.current_user.to_dict())


@bp.post("/logout")
@login_required
def logout():
    return ok(None, "已退出")
