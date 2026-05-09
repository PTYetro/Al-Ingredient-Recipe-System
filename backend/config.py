import os
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
    ROOT_DIR = os.path.dirname(BASE_DIR)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    ROOT_DIR = os.path.dirname(BASE_DIR)


class Config:
    SECRET_KEY = "yolo-recipe-secret-key-2026"

    DB_PATH = os.path.join(ROOT_DIR, "data", "app.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DB_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_DIR = os.path.join(ROOT_DIR, "uploads")
    DATASET_DIR = os.path.join(ROOT_DIR, "datasets")
    WEIGHTS_DIR = os.path.join(ROOT_DIR, "weights")

    MODEL_PATH = os.path.join(WEIGHTS_DIR, "yolov5n.onnx")
    MODEL_DOWNLOAD_URL = (
        "https://github.com/ultralytics/yolov5/releases/download/v7.0/yolov5n.onnx"
    )

    MAX_UPLOAD_SIZE = 16 * 1024 * 1024
    ALLOWED_IMAGE_EXT = {"jpg", "jpeg", "png", "gif", "bmp", "webp"}

    CONF_THRESHOLD = 0.35
    NMS_THRESHOLD = 0.45

    TOKEN_TTL_SECONDS = 7 * 24 * 3600
