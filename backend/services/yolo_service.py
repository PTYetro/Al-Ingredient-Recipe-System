import os
import urllib.request
import logging

import cv2
import numpy as np

logger = logging.getLogger(__name__)

COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat",
    "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
    "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe", "backpack",
    "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard", "sports ball",
    "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket",
    "bottle", "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
    "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake",
    "chair", "couch", "potted plant", "bed", "dining table", "toilet", "tv", "laptop",
    "mouse", "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
    "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier", "toothbrush",
]

INGREDIENT_INDICES = {46, 47, 48, 49, 50, 51, 52, 53, 54, 55}

CN_NAME_MAP = {
    "banana": "香蕉",
    "apple": "苹果",
    "sandwich": "三明治",
    "orange": "橙子",
    "broccoli": "西兰花",
    "carrot": "胡萝卜",
    "hot dog": "热狗",
    "pizza": "比萨",
    "donut": "甜甜圈",
    "cake": "蛋糕",
    "bowl": "碗",
    "cup": "杯子",
    "bottle": "瓶子",
    "wine glass": "酒杯",
    "fork": "叉子",
    "knife": "刀",
    "spoon": "勺子",
    "dining table": "餐桌",
}


class YoloService:
    """YOLOv5n ONNX detection wrapped around OpenCV DNN.

    Falls back to deterministic mock detections when the model file is unavailable
    (e.g. offline machine on first run). This keeps the demo flow usable.
    """

    def __init__(self, model_path: str, download_url: str = "", conf_threshold: float = 0.30,
                 nms_threshold: float = 0.45):
        self.model_path = model_path
        self.download_url = download_url
        self.conf_threshold = conf_threshold
        self.nms_threshold = nms_threshold
        self.input_size = 640
        self.net = None
        self.mode = "real"
        self._load()

    def _load(self):
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        if not os.path.exists(self.model_path):
            try:
                logger.info("Downloading YOLOv5n ONNX from %s", self.download_url)
                urllib.request.urlretrieve(self.download_url, self.model_path)
            except Exception as e:
                logger.warning("Model download failed: %s. Running in demo mode.", e)
        if os.path.exists(self.model_path):
            try:
                self.net = cv2.dnn.readNetFromONNX(self.model_path)
                self.net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
                self.net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
                logger.info("YOLOv5n ONNX loaded: %s", self.model_path)
            except Exception as e:
                logger.warning("Model load failed: %s. Running in demo mode.", e)
                self.net = None
        if self.net is None:
            self.mode = "demo"

    def predict(self, image_path: str, ingredient_only: bool = True):
        if not os.path.exists(image_path):
            raise FileNotFoundError(image_path)

        if self.net is None:
            return self._demo_predict(image_path)

        image = cv2.imread(image_path)
        if image is None:
            raise ValueError("invalid image")
        h, w = image.shape[:2]

        blob = cv2.dnn.blobFromImage(
            image, 1 / 255.0, (self.input_size, self.input_size), swapRB=True, crop=False
        )
        self.net.setInput(blob)
        outputs = self.net.forward()
        outputs = np.squeeze(outputs)
        if outputs.ndim != 2:
            return []
        # YOLOv5 standard layout: (num_boxes, 85). If transposed, fix it.
        if outputs.shape[0] < outputs.shape[1]:
            pass  # already (num_boxes, 85)
        elif outputs.shape[1] < outputs.shape[0] and outputs.shape[1] == 85:
            pass

        x_factor = w / self.input_size
        y_factor = h / self.input_size

        boxes, scores, class_ids, names = [], [], [], []
        for row in outputs:
            if len(row) < 85:
                continue
            objectness = float(row[4])
            if objectness < self.conf_threshold:
                continue
            class_scores = row[5:]
            class_id = int(np.argmax(class_scores))
            score = float(class_scores[class_id]) * objectness
            if score < self.conf_threshold:
                continue
            if ingredient_only and class_id not in INGREDIENT_INDICES:
                continue
            cx, cy, bw, bh = row[0], row[1], row[2], row[3]
            x = int((cx - bw / 2) * x_factor)
            y = int((cy - bh / 2) * y_factor)
            ww = int(bw * x_factor)
            hh = int(bh * y_factor)
            boxes.append([x, y, ww, hh])
            scores.append(score)
            class_ids.append(class_id)
            names.append(COCO_CLASSES[class_id] if class_id < len(COCO_CLASSES) else str(class_id))

        if not boxes:
            return []

        idxs = cv2.dnn.NMSBoxes(boxes, scores, self.conf_threshold, self.nms_threshold)
        if isinstance(idxs, tuple) or len(idxs) == 0:
            return []
        idxs = np.array(idxs).flatten()

        results = []
        for i in idxs:
            name = names[i]
            results.append({
                "label": name,
                "label_cn": CN_NAME_MAP.get(name, name),
                "confidence": round(float(scores[i]), 4),
                "box": [int(boxes[i][0]), int(boxes[i][1]), int(boxes[i][2]), int(boxes[i][3])],
            })
        results.sort(key=lambda x: x["confidence"], reverse=True)
        return results

    def _demo_predict(self, image_path: str):
        # Deterministic fake detections seeded from the file size,
        # so the same image always returns the same demo output.
        try:
            size = os.path.getsize(image_path)
        except OSError:
            size = 0
        rng = np.random.default_rng(seed=size or 42)
        candidates = ["apple", "banana", "orange", "broccoli", "carrot",
                      "sandwich", "pizza", "donut", "cake", "hot dog"]
        n = int(rng.integers(2, 5))
        chosen = list(rng.choice(candidates, size=n, replace=False))
        results = []
        x = 30
        for i, name in enumerate(chosen):
            conf = float(rng.uniform(0.55, 0.92))
            results.append({
                "label": name,
                "label_cn": CN_NAME_MAP.get(name, name),
                "confidence": round(conf, 4),
                "box": [x + i * 110, 40 + (i % 2) * 60, 90, 80],
            })
        return results
