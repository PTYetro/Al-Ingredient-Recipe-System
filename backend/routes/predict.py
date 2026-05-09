import os
import time
import uuid

from flask import Blueprint, current_app, request

from utils.auth import login_required
from utils.response import ok, fail

bp = Blueprint("predict", __name__)

ALLOWED_EXT = {"jpg", "jpeg", "png", "gif", "bmp", "webp"}


def _save_upload(file_storage, sub="detect"):
    upload_dir = current_app.config["UPLOAD_DIR"]
    sub_dir = os.path.join(upload_dir, sub)
    os.makedirs(sub_dir, exist_ok=True)
    ext = (file_storage.filename or "").rsplit(".", 1)[-1].lower()
    if ext not in ALLOWED_EXT:
        raise ValueError("仅支持 jpg/jpeg/png/gif/bmp/webp 格式")
    filename = f"{int(time.time())}_{uuid.uuid4().hex[:8]}.{ext}"
    path = os.path.join(sub_dir, filename)
    file_storage.save(path)
    return path, f"/uploads/{sub}/{filename}"


@bp.post("/detect")
@login_required
def detect():
    if "file" not in request.files:
        return fail("请上传图片字段 file")
    f = request.files["file"]
    if not f or not f.filename:
        return fail("文件为空")
    try:
        path, url = _save_upload(f, sub="detect")
    except ValueError as e:
        return fail(str(e))
    yolo = current_app.extensions.get("yolo_service")
    if yolo is None:
        return fail("检测服务未初始化", 500), 500
    t0 = time.time()
    detections = yolo.predict(path)
    cost_ms = int((time.time() - t0) * 1000)
    return ok({
        "image_url": url,
        "detections": detections,
        "cost_ms": cost_ms,
        "mode": yolo.mode,
        "count": len(detections),
    })
