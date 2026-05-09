from datetime import datetime, timedelta

from flask import Blueprint
from sqlalchemy import func

from models import db, User, Recipe, Ingredient, Favorite, CookRecord, TrainTask, ModelVersion
from utils.auth import role_required
from utils.response import ok

bp = Blueprint("dashboard", __name__)


@bp.get("/stats")
@role_required("admin")
def stats():
    now = datetime.utcnow()
    user_count = User.query.count()
    recipe_count = Recipe.query.count()
    ingredient_count = Ingredient.query.count()
    favorite_count = Favorite.query.count()
    cook_record_count = CookRecord.query.count()
    train_task_count = TrainTask.query.count()
    model_count = ModelVersion.query.count()

    diff = (
        db.session.query(Recipe.difficulty, func.count(Recipe.id))
        .group_by(Recipe.difficulty).all()
    )
    difficulty_dist = [{"name": d, "value": c} for d, c in diff]

    cat = (
        db.session.query(Ingredient.category, func.count(Ingredient.id))
        .group_by(Ingredient.category).all()
    )
    category_dist = [{"name": c, "value": v} for c, v in cat]

    days = []
    register_series = []
    cook_series = []
    for i in range(29, -1, -1):
        d = (now - timedelta(days=i)).date()
        next_d = d + timedelta(days=1)
        days.append(d.strftime("%m-%d"))
        register_series.append(
            User.query.filter(User.created_at >= d, User.created_at < next_d).count()
        )
        cook_series.append(
            CookRecord.query.filter(CookRecord.created_at >= d, CookRecord.created_at < next_d).count()
        )

    top_rows = (
        db.session.query(Recipe, func.count(Favorite.id).label("cnt"))
        .outerjoin(Favorite, Favorite.recipe_id == Recipe.id)
        .group_by(Recipe.id)
        .order_by(func.count(Favorite.id).desc())
        .limit(8).all()
    )
    top_recipes = [
        {"id": r.id, "title": r.title, "favorite_count": int(c), "image_url": r.image_url}
        for r, c in top_rows
    ]

    return ok({
        "summary": {
            "user_count": user_count,
            "recipe_count": recipe_count,
            "ingredient_count": ingredient_count,
            "favorite_count": favorite_count,
            "cook_record_count": cook_record_count,
            "train_task_count": train_task_count,
            "model_count": model_count,
        },
        "difficulty_dist": difficulty_dist,
        "category_dist": category_dist,
        "trend": {
            "days": days,
            "register": register_series,
            "cook": cook_series,
        },
        "top_recipes": top_recipes,
    })
