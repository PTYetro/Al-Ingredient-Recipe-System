from flask import Blueprint, g, request

from models import db, Recipe, RecipeIngredient, Ingredient
from utils.auth import login_required, role_required
from utils.response import ok, fail

bp = Blueprint("recipe", __name__)


@bp.get("")
def list_recipes():
    keyword = (request.args.get("keyword") or "").strip()
    status = request.args.get("status") or "approved"
    difficulty = request.args.get("difficulty") or ""
    page = max(int(request.args.get("page", 1)), 1)
    size = min(max(int(request.args.get("size", 12)), 1), 100)

    q = Recipe.query
    if status and status != "all":
        q = q.filter(Recipe.status == status)
    if keyword:
        like = f"%{keyword}%"
        q = q.filter(db.or_(Recipe.title.ilike(like), Recipe.description.ilike(like)))
    if difficulty:
        q = q.filter(Recipe.difficulty == difficulty)

    total = q.count()
    items = (
        q.order_by(Recipe.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
        .all()
    )
    return ok({
        "total": total,
        "page": page,
        "size": size,
        "items": [r.to_dict() for r in items],
    })


@bp.get("/<int:rid>")
def detail(rid):
    r = Recipe.query.get(rid)
    if not r:
        return fail("菜谱不存在", 404), 404
    return ok(r.to_dict(include_ingredients=True))


@bp.post("")
@role_required("admin", "nutritionist")
def create():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return fail("标题不能为空")
    recipe = Recipe(
        title=title,
        description=data.get("description") or "",
        steps=data.get("steps") or "",
        difficulty=data.get("difficulty") or "easy",
        cook_minutes=int(data.get("cook_minutes") or 30),
        image_url=data.get("image_url") or "",
        status=data.get("status") or "approved",
        author_id=g.current_user.id,
    )
    db.session.add(recipe)
    db.session.flush()

    for item in data.get("ingredients") or []:
        ing_name = (item.get("name") or "").strip()
        if not ing_name:
            continue
        ing = Ingredient.query.filter_by(name=ing_name).first()
        if not ing:
            ing = Ingredient(name=ing_name, category=item.get("category") or "other")
            db.session.add(ing)
            db.session.flush()
        db.session.add(RecipeIngredient(
            recipe_id=recipe.id,
            ingredient_id=ing.id,
            amount=item.get("amount") or "适量",
        ))

    db.session.commit()
    return ok(recipe.to_dict(include_ingredients=True), "创建成功")


@bp.put("/<int:rid>")
@role_required("admin", "nutritionist")
def update(rid):
    r = Recipe.query.get(rid)
    if not r:
        return fail("菜谱不存在", 404), 404
    data = request.get_json(silent=True) or {}
    for f in ("title", "description", "steps", "difficulty", "image_url", "status"):
        if f in data:
            setattr(r, f, data[f])
    if "cook_minutes" in data:
        r.cook_minutes = int(data["cook_minutes"])

    if "ingredients" in data:
        RecipeIngredient.query.filter_by(recipe_id=r.id).delete()
        for item in data["ingredients"]:
            ing_name = (item.get("name") or "").strip()
            if not ing_name:
                continue
            ing = Ingredient.query.filter_by(name=ing_name).first()
            if not ing:
                ing = Ingredient(name=ing_name, category=item.get("category") or "other")
                db.session.add(ing)
                db.session.flush()
            db.session.add(RecipeIngredient(
                recipe_id=r.id,
                ingredient_id=ing.id,
                amount=item.get("amount") or "适量",
            ))

    db.session.commit()
    return ok(r.to_dict(include_ingredients=True), "更新成功")


@bp.delete("/<int:rid>")
@role_required("admin")
def remove(rid):
    r = Recipe.query.get(rid)
    if not r:
        return fail("菜谱不存在", 404), 404
    db.session.delete(r)
    db.session.commit()
    return ok(None, "删除成功")


@bp.post("/<int:rid>/approve")
@role_required("admin")
def approve(rid):
    r = Recipe.query.get(rid)
    if not r:
        return fail("菜谱不存在", 404), 404
    r.status = "approved"
    db.session.commit()
    return ok(r.to_dict(), "审核通过")
