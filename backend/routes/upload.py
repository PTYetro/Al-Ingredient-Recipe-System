import os
import time
import uuid

from flask import Blueprint, current_app, request

from utils.auth import login_required
from utils.response import ok, fail

bp = Blueprint("upload", __name__)

ALLOWED_EXT = {"jpg", "jpeg", "png", "gif", "bmp", "webp"}


@bp.post("/image")
@login_required
def upload_image():
    if "file" not in request.files:
        return fail("缺少 file 字段")
    f = request.files["file"]
    if not f or not f.filename:
        return fail("文件为空")
    ext = (f.filename.rsplit(".", 1)[-1] or "").lower()
    if ext not in ALLOWED_EXT:
        return fail("仅支持 jpg/jpeg/png/gif/bmp/webp")
    sub = (request.form.get("type") or "recipe").strip().replace("..", "")
    sub_dir = os.path.join(current_app.config["UPLOAD_DIR"], sub)
    os.makedirs(sub_dir, exist_ok=True)
    name = f"{int(time.time())}_{uuid.uuid4().hex[:8]}.{ext}"
    path = os.path.join(sub_dir, name)
    f.save(path)
    return ok({"url": f"/uploads/{sub}/{name}", "filename": name})
