from flask import Blueprint, request

from services.recommend_service import recommend_by_ingredients
from utils.response import ok, fail

bp = Blueprint("recommend", __name__)


@bp.post("/by-ingredients")
def by_ingredients():
    data = request.get_json(silent=True) or {}
    names = data.get("ingredients") or []
    if not isinstance(names, list):
        return fail("ingredients 必须是数组")
    limit = int(data.get("limit") or 10)
    items = recommend_by_ingredients(names, limit=limit)
    return ok({"items": items, "total": len(items)})
