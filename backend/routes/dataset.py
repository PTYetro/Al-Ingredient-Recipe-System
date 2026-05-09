from flask import Blueprint, request

from models import db, Dataset
from utils.auth import role_required
from utils.response import ok, fail

bp = Blueprint("dataset", __name__)


@bp.get("")
@role_required("admin")
def list_datasets():
    items = Dataset.query.order_by(Dataset.created_at.desc()).all()
    return ok({"items": [d.to_dict() for d in items], "total": len(items)})


@bp.post("")
@role_required("admin")
def create_dataset():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return fail("数据集名称不能为空")
    d = Dataset(
        name=name,
        description=data.get("description") or "",
        image_count=int(data.get("image_count") or 0),
        class_count=int(data.get("class_count") or 0),
        source=data.get("source") or "custom",
    )
    db.session.add(d)
    db.session.commit()
    return ok(d.to_dict(), "数据集已创建")


@bp.get("/<int:did>")
@role_required("admin")
def detail(did):
    d = Dataset.query.get(did)
    if not d:
        return fail("数据集不存在", 404), 404
    return ok(d.to_dict())


@bp.put("/<int:did>")
@role_required("admin")
def update(did):
    d = Dataset.query.get(did)
    if not d:
        return fail("数据集不存在", 404), 404
    data = request.get_json(silent=True) or {}
    for f in ("name", "description", "source"):
        if f in data:
            setattr(d, f, data[f])
    if "image_count" in data:
        d.image_count = int(data["image_count"])
    if "class_count" in data:
        d.class_count = int(data["class_count"])
    db.session.commit()
    return ok(d.to_dict(), "已更新")


@bp.delete("/<int:did>")
@role_required("admin")
def remove(did):
    d = Dataset.query.get(did)
    if not d:
        return fail("数据集不存在", 404), 404
    db.session.delete(d)
    db.session.commit()
    return ok(None, "已删除")
