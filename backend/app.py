import logging
import os
import sys

from flask import Flask, send_from_directory
from flask_cors import CORS

from config import Config
from models import db
from routes import register_blueprints
from seed import seed_data
from services.yolo_service import YoloService
from utils.response import fail


def create_app() -> Flask:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    app = Flask(__name__)
    app.config.from_object(Config)

    for d in (
        os.path.dirname(app.config["DB_PATH"]),
        app.config["UPLOAD_DIR"],
        app.config["DATASET_DIR"],
        app.config["WEIGHTS_DIR"],
    ):
        os.makedirs(d, exist_ok=True)

    CORS(app, supports_credentials=True)
    db.init_app(app)

    yolo_service = YoloService(
        model_path=app.config["MODEL_PATH"],
        download_url=app.config["MODEL_DOWNLOAD_URL"],
        conf_threshold=app.config["CONF_THRESHOLD"],
        nms_threshold=app.config["NMS_THRESHOLD"],
    )
    app.extensions["yolo_service"] = yolo_service

    register_blueprints(app)

    @app.route("/uploads/<path:filename>")
    def serve_upload(filename):
        return send_from_directory(app.config["UPLOAD_DIR"], filename)

    @app.route("/api/health")
    def health():
        return {"code": 200, "msg": "ok", "data": {
            "yolo_mode": yolo_service.mode,
            "model_path": yolo_service.model_path,
        }}

    @app.errorhandler(404)
    def not_found(_):
        return fail("not found", 404), 404

    @app.errorhandler(500)
    def server_error(e):
        app.logger.exception(e)
        return fail("服务器内部错误", 500), 500

    with app.app_context():
        db.create_all()
        seed_data()

    return app


if __name__ == "__main__":
    app = create_app()
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", 5010))
    app.run(host=host, port=port, debug=False)
