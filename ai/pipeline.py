"""Production pipeline: validate image -> detect/segment -> crop -> classify -> merge."""
import config
from .classifier import Classifier
from .detector import Detector
from .preprocessing import make_crops
from .visualization import get_status

class Pipeline:
    def __init__(self):
        self.detector = Detector()
        self.classifier = Classifier()

    def run(self, image):
        detections = self.detector.predict(image)
        if not detections:
            return []
        # Exactly one crop per detection; make_crops preserves detection order, so
        # prediction[i] always belongs to detections[i].
        crops = make_crops(image, detections)
        predictions = self.classifier.predict(crops)
        if len(predictions) != len(detections):
            raise RuntimeError("Classifier output count does not match detected objects")
        objects = []
        for object_id, (detection, prediction) in enumerate(zip(detections, predictions), start=1):
            class_name, confidence = prediction["class_name"], float(prediction["confidence"])
            detector_label = detection["label"]
            objects.append({
                "object_id": object_id, "class_name": class_name, "confidence": confidence,
                "top_k": prediction["top_k"], "detector_label": detector_label,
                "detection_score": float(detection["score"]), "bbox": detection["bbox"],
                "mask": detection["mask"], "status": get_status(class_name, detector_label),
                "needs_review": class_name != detector_label or confidence < config.REVIEW_THRESHOLD,
            })
        return objects
