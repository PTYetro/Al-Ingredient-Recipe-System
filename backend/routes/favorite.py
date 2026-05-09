from flask import Blueprint, g, request

from models import db, Favorite, Recipe
from utils.auth import login_required
from utils.response import ok, fail

bp = Blueprint("favorite", __name__)


@bp.get("")
@login_required
def list_favorites():
    items = (
        Favorite.query.filter_by(user_id=g.current_user.id)
        .order_by(Favorite.created_at.desc())
        .all()
    )
    return ok({"items": [f.to_dict() for f in items], "total": len(items)})


@bp.post("")
@login_required
def add_favorite():
    data = request.get_json(silent=True) or {}
    rid = data.get("recipe_id")
    if not rid:
        return fail("缺少 recipe_id")
    if not Recipe.query.get(rid):
        return fail("菜谱不存在", 404), 404
    exists = Favorite.query.filter_by(user_id=g.current_user.id, recipe_id=rid).first()
    if exists:
        return ok(exists.to_dict(), "已收藏")
    fav = Favorite(user_id=g.current_user.id, recipe_id=rid)
    db.session.add(fav)
    db.session.commit()
    return ok(fav.to_dict(), "收藏成功")


@bp.delete("/<int:rid>")
@login_required
def remove_favorite(rid):
    fav = Favorite.query.filter_by(user_id=g.current_user.id, recipe_id=rid).first()
    if not fav:
        return fail("未收藏", 404), 404
    db.session.delete(fav)
    db.session.commit()
    return ok(None, "已取消收藏")


@bp.get("/check/<int:rid>")
@login_required
def check_favorite(rid):
    fav = Favorite.query.filter_by(user_id=g.current_user.id, recipe_id=rid).first()
    return ok({"favorited": bool(fav)})
