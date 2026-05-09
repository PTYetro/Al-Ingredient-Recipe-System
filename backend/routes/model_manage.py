from flask import Blueprint, request

from models import db, ModelVersion
from utils.auth import role_required
from utils.response import ok, fail

bp = Blueprint("model_manage", __name__)


@bp.get("")
@role_required("admin")
def list_models():
    items = ModelVersion.query.order_by(ModelVersion.created_at.desc()).all()
    return ok({"items": [m.to_dict() for m in items], "total": len(items)})


@bp.post("")
@role_required("admin")
def create_model():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return fail("版本名称不能为空")
    m = ModelVersion(
        name=name,
        weight_path=data.get("weight_path") or "weights/yolov5n.onnx",
        map50=float(data.get("map50") or 0.0),
        note=data.get("note") or "",
        is_active=False,
    )
    db.session.add(m)
    db.session.commit()
    return ok(m.to_dict(), "模型版本已登记")


@bp.post("/<int:mid>/activate")
@role_required("admin")
def activate(mid):
    m = ModelVersion.query.get(mid)
    if not m:
        return fail("模型不存在", 404), 404
    ModelVersion.query.update({ModelVersion.is_active: False})
    m.is_active = True
    db.session.commit()
    return ok(m.to_dict(), f"已激活 {m.name}")


@bp.delete("/<int:mid>")
@role_required("admin")
def remove(mid):
    m = ModelVersion.query.get(mid)
    if not m:
        return fail("模型不存在", 404), 404
    if m.is_active:
        return fail("当前激活的模型不能删除")
    db.session.delete(m)
    db.session.commit()
    return ok(None, "已删除")
