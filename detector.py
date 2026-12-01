import torch
torch.backends.mkldnn.enabled = False     # turn off the speed-booster that crashes on some laptops

from ultralytics import YOLO
from ultralytics import YOLO

DEFAULT_THRESHOLD = 0.5          # most gestures: the brain must be 50% sure
THRESHOLDS = {
    "zoom in": 0.25,             # zoom in is harder for the brain, so 25% is enough
    "click": 0.3,        # new: accept click when the brain is 30% sure

}


class Detector:
    def __init__(self, model_path="models/best_v2.pt"):
        self.model = YOLO(model_path)

    def detect(self, frame):
        # Ask the brain, and let it tell us guesses down to 20% sure
        result = self.model.predict(frame, conf=0.2, verbose=False)[0]

        best_label, best_conf, best_box = None, 0.0, None
        for i in range(len(result.boxes)):                   # look at every box it found
            label = self.model.names[int(result.boxes.cls[i])]
            conf = float(result.boxes.conf[i])
            needed = THRESHOLDS.get(label, DEFAULT_THRESHOLD)  # this gesture's own rule
            if conf >= needed and conf > best_conf:          # passes its rule AND is the most sure so far
                best_label, best_conf = label, conf
                best_box = result.boxes.xyxy[i].tolist()
        return best_label, best_conf, best_box               # (None, 0, None) if nothing passed