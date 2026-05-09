from flask import Blueprint, g, request

from models import db, CookRecord, Recipe
from utils.auth import login_required
from utils.response import ok, fail

bp = Blueprint("cook_record", __name__)


@bp.get("")
@login_required
def list_records():
    q = CookRecord.query
    if g.current_user.role != "admin":
        q = q.filter_by(user_id=g.current_user.id)
    items = q.order_by(CookRecord.created_at.desc()).limit(200).all()
    return ok({"items": [r.to_dict() for r in items], "total": len(items)})


@bp.post("")
@login_required
def add_record():
    data = request.get_json(silent=True) or {}
    rid = data.get("recipe_id")
    if not rid:
        return fail("缺少 recipe_id")
    if not Recipe.query.get(rid):
        return fail("菜谱不存在", 404), 404
    rating = int(data.get("rating") or 5)
    rating = max(1, min(5, rating))
    rec = CookRecord(
        user_id=g.current_user.id,
        recipe_id=rid,
        rating=rating,
        status=data.get("status") or "done",
        note=data.get("note") or "",
    )
    db.session.add(rec)
    db.session.commit()
    return ok(rec.to_dict(), "记录已保存")


@bp.delete("/<int:cid>")
@login_required
def remove(cid):
    rec = CookRecord.query.get(cid)
    if not rec:
        return fail("记录不存在", 404), 404
    if rec.user_id != g.current_user.id and g.current_user.role != "admin":
        return fail("权限不足", 403), 403
    db.session.delete(rec)
    db.session.commit()
    return ok(None, "已删除")
