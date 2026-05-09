from flask import Blueprint, g, request

from models import db, User
from utils.auth import login_required, role_required
from utils.response import ok, fail

bp = Blueprint("user", __name__)


@bp.get("")
@role_required("admin")
def list_users():
    items = User.query.order_by(User.id.asc()).all()
    return ok({"items": [u.to_dict() for u in items], "total": len(items)})


@bp.put("/me")
@login_required
def update_me():
    data = request.get_json(silent=True) or {}
    user = g.current_user
    if "nickname" in data:
        user.nickname = data["nickname"]
    if "avatar" in data:
        user.avatar = data["avatar"]
    if data.get("password"):
        if len(data["password"]) < 6:
            return fail("密码至少6位")
        if data.get("old_password") != user.password:
            return fail("原密码错误")
        user.password = data["password"]
    db.session.commit()
    return ok(user.to_dict(), "已更新")


@bp.delete("/<int:uid>")
@role_required("admin")
def remove(uid):
    user = User.query.get(uid)
    if not user:
        return fail("用户不存在", 404), 404
    if user.username == "admin":
        return fail("不能删除超级管理员")
    db.session.delete(user)
    db.session.commit()
    return ok(None, "已删除")


@bp.put("/<int:uid>/role")
@role_required("admin")
def change_role(uid):
    user = User.query.get(uid)
    if not user:
        return fail("用户不存在", 404), 404
    data = request.get_json(silent=True) or {}
    role = data.get("role")
    if role not in {"user", "nutritionist", "admin"}:
        return fail("角色非法")
    user.role = role
    db.session.commit()
    return ok(user.to_dict(), "已更新")
