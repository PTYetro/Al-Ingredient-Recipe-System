from flask import Blueprint, request

from models import db, Ingredient
from utils.auth import login_required, role_required
from utils.response import ok, fail

bp = Blueprint("ingredient", __name__)


@bp.get("")
def list_ing():
    keyword = (request.args.get("keyword") or "").strip()
    category = request.args.get("category") or ""
    q = Ingredient.query
    if keyword:
        q = q.filter(db.or_(
            Ingredient.name.ilike(f"%{keyword}%"),
            Ingredient.name_en.ilike(f"%{keyword}%"),
        ))
    if category:
        q = q.filter(Ingredient.category == category)
    items = q.order_by(Ingredient.id.asc()).all()
    return ok({"items": [i.to_dict() for i in items], "total": len(items)})


@bp.post("")
@role_required("admin", "nutritionist")
def create():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return fail("名称不能为空")
    if Ingredient.query.filter_by(name=name).first():
        return fail("食材已存在")
    ing = Ingredient(
        name=name,
        name_en=data.get("name_en") or "",
        category=data.get("category") or "other",
        image_url=data.get("image_url") or "",
    )
    db.session.add(ing)
    db.session.commit()
    return ok(ing.to_dict(), "已创建")


@bp.delete("/<int:iid>")
@role_required("admin")
def remove(iid):
    ing = Ingredient.query.get(iid)
    if not ing:
        return fail("食材不存在", 404), 404
    db.session.delete(ing)
    db.session.commit()
    return ok(None, "已删除")
