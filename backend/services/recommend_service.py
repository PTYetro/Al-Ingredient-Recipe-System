from sqlalchemy import func, desc

from models import db, Ingredient, Recipe, RecipeIngredient, Favorite, CookRecord


def recommend_by_ingredients(names, limit=10):
    """Match recipes by how many of the given ingredients they use.

    Returns recipes sorted by match_count desc, then by created_at desc.
    Each result includes match_count, total_count, matched ingredient names,
    favorite count and average rating to help the UI surface popularity.
    """
    if not names:
        return []
    names = [n.strip() for n in names if n and n.strip()]
    if not names:
        return []

    ingredients = Ingredient.query.filter(Ingredient.name.in_(names)).all()
    # also try matching by english name and Chinese name fragment
    if not ingredients:
        ingredients = Ingredient.query.filter(
            db.or_(*[Ingredient.name.ilike(f"%{n}%") for n in names])
        ).all()
    if not ingredients:
        return []

    ing_ids = [i.id for i in ingredients]
    matched_id_to_name = {i.id: i.name for i in ingredients}

    rows = (
        db.session.query(
            RecipeIngredient.recipe_id,
            func.count(RecipeIngredient.ingredient_id).label("match_count"),
        )
        .filter(RecipeIngredient.ingredient_id.in_(ing_ids))
        .group_by(RecipeIngredient.recipe_id)
        .order_by(desc("match_count"))
        .limit(limit * 3)
        .all()
    )
    if not rows:
        return []

    recipe_ids = [r.recipe_id for r in rows]
    match_map = {r.recipe_id: r.match_count for r in rows}

    recipes = Recipe.query.filter(
        Recipe.id.in_(recipe_ids), Recipe.status == "approved"
    ).all()

    fav_counts = dict(
        db.session.query(Favorite.recipe_id, func.count(Favorite.id))
        .filter(Favorite.recipe_id.in_(recipe_ids))
        .group_by(Favorite.recipe_id)
        .all()
    )
    rating_avgs = dict(
        db.session.query(CookRecord.recipe_id, func.avg(CookRecord.rating))
        .filter(CookRecord.recipe_id.in_(recipe_ids))
        .group_by(CookRecord.recipe_id)
        .all()
    )

    results = []
    for r in recipes:
        all_ing = [ri.ingredient_id for ri in r.ingredients]
        matched_names = [
            matched_id_to_name[i] for i in all_ing if i in matched_id_to_name
        ]
        results.append({
            **r.to_dict(include_ingredients=True),
            "match_count": int(match_map.get(r.id, 0)),
            "total_count": len(all_ing),
            "matched_ingredients": matched_names,
            "favorite_count": int(fav_counts.get(r.id, 0)),
            "avg_rating": round(float(rating_avgs.get(r.id) or 0.0), 2),
        })

    results.sort(
        key=lambda x: (x["match_count"], x["favorite_count"], x["avg_rating"]),
        reverse=True,
    )
    return results[:limit]
