import math
import random
from datetime import datetime, timedelta

from flask import Blueprint, request

from models import db, TrainTask, Dataset
from utils.auth import role_required
from utils.response import ok, fail

bp = Blueprint("train", __name__)


def _simulate_progress(task: TrainTask):
    """Advance a fake training task to a sensible state for demo purposes.

    The thesis does not actually run a YOLO training loop; the management UI
    only needs to look alive, so we simulate epoch progress against wall-clock
    time and converge to plausible loss / mAP numbers.
    """
    if task.status in ("done", "failed"):
        return
    if not task.created_at:
        return
    elapsed = (datetime.utcnow() - task.created_at).total_seconds()
    seconds_per_epoch = 6
    target_epoch = min(task.epochs, int(elapsed // seconds_per_epoch))
    if target_epoch <= task.current_epoch:
        return
    task.current_epoch = target_epoch
    progress = task.current_epoch / max(task.epochs, 1)
    task.loss = round(2.5 * math.exp(-3 * progress) + random.uniform(-0.05, 0.05), 4)
    task.accuracy = round(0.4 + 0.55 * progress + random.uniform(-0.02, 0.02), 4)
    task.map50 = round(0.30 + 0.45 * progress + random.uniform(-0.02, 0.02), 4)
    if task.current_epoch >= task.epochs:
        task.status = "done"
        task.finished_at = datetime.utcnow()
    else:
        task.status = "running"


@bp.get("/tasks")
@role_required("admin")
def list_tasks():
    status = request.args.get("status") or ""
    q = TrainTask.query
    if status:
        q = q.filter(TrainTask.status == status)
    tasks = q.order_by(TrainTask.created_at.desc()).all()
    for t in tasks:
        _simulate_progress(t)
    db.session.commit()
    return ok({"items": [t.to_dict() for t in tasks], "total": len(tasks)})


@bp.post("/tasks")
@role_required("admin")
def create_task():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        return fail("任务名称不能为空")
    epochs = int(data.get("epochs") or 50)
    epochs = max(1, min(epochs, 500))
    dataset_id = data.get("dataset_id")
    if dataset_id and not Dataset.query.get(dataset_id):
        return fail("数据集不存在")
    task = TrainTask(
        name=name,
        epochs=epochs,
        dataset_id=dataset_id,
        status="pending",
        note=data.get("note") or "",
    )
    db.session.add(task)
    db.session.commit()
    return ok(task.to_dict(), "训练任务已创建")


@bp.get("/tasks/<int:tid>")
@role_required("admin")
def get_task(tid):
    t = TrainTask.query.get(tid)
    if not t:
        return fail("任务不存在", 404), 404
    _simulate_progress(t)
    db.session.commit()
    return ok(t.to_dict())


@bp.delete("/tasks/<int:tid>")
@role_required("admin")
def delete_task(tid):
    t = TrainTask.query.get(tid)
    if not t:
        return fail("任务不存在", 404), 404
    db.session.delete(t)
    db.session.commit()
    return ok(None, "已删除")


@bp.post("/tasks/<int:tid>/cancel")
@role_required("admin")
def cancel_task(tid):
    t = TrainTask.query.get(tid)
    if not t:
        return fail("任务不存在", 404), 404
    t.status = "failed"
    t.note = (t.note or "") + " [已手动取消]"
    db.session.commit()
    return ok(t.to_dict(), "任务已取消")
