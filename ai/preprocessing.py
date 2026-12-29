"""Image validation, preprocessing, crops and model-output postprocessing."""
import io
import warnings

import numpy as np
from PIL import Image, ImageOps

import config

IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def load_image(file):
    """Safely decode an uploaded PNG/JPEG, reject corrupt files, return upright RGB."""
    try:
        raw = file.read() if hasattr(file, "read") else open(file, "rb").read()
        if not raw:
            raise ValueError("The uploaded image is empty")
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as probe:
                if probe.format not in ("PNG", "JPEG"):
                    raise ValueError("Only PNG and JPG images are supported")
                probe.verify()
            with Image.open(io.BytesIO(raw)) as decoded:
                if getattr(decoded, "n_frames", 1) != 1:
                    raise ValueError("Animated images are not supported")
                decoded.load()
                image = ImageOps.exif_transpose(decoded).convert("RGB")
        if image.width < 2 or image.height < 2:
            raise ValueError("Image dimensions are too small")
        return image
    except ValueError:
        raise
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        raise ValueError("Image dimensions are too large") from error
    except Exception as error:
        raise ValueError("The file is not a valid PNG or JPG image") from error


# ---------- Mask R-CNN (torchvision) ----------
def preprocess_for_maskrcnn(image):
    """Match Notebook predict(): RGB -> CHW float32 tensor with values in [0, 1].

    Do not resize or apply ImageNet normalization here. Mask R-CNN's internal
    GeneralizedRCNNTransform performs its configured resize/normalization.
    """
    import torch

    array = np.array(image.convert("RGB"))
    return torch.from_numpy(array).permute(2, 0, 1).float().div(255.0)


def mask_to_polygon(mask, bbox):
    """Binary mask [H, W] -> polygon of its largest region. Falls back to the box corners."""
    import cv2

    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        largest = max(contours, key=cv2.contourArea)
        points = cv2.approxPolyDP(largest, 0.005 * cv2.arcLength(largest, True), True)
        if len(points) >= 3:
            return [[int(x), int(y)] for x, y in points.reshape(-1, 2)]
    x1, y1, x2, y2 = bbox
    return [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]


def postprocess_detections(output, width, height, threshold=None, classes=None):
    """torchvision Mask R-CNN output for ONE image -> list of
    {"bbox", "mask", "label", "score"} in original image pixels.
    Assumes label 0 is background and 1..N follow `classes`."""
    threshold = config.DETECTION_THRESHOLD if threshold is None else threshold
    classes = config.CLASSES if classes is None else classes
    detections = []
    rows = zip(output["boxes"].cpu().numpy(), output["labels"].cpu().tolist(),
               output["scores"].cpu().tolist(), output["masks"].cpu().numpy())
    for box, label, score, mask in rows:
        if score < threshold:
            continue
        if not 1 <= label <= len(classes):
            raise ValueError(f"Detector returned unknown class id {label}")
        x1 = max(0, int(np.floor(box[0])))
        y1 = max(0, int(np.floor(box[1])))
        x2 = min(width, int(np.ceil(box[2])))
        y2 = min(height, int(np.ceil(box[3])))
        if x2 <= x1 or y2 <= y1:
            continue
        bbox = [x1, y1, x2, y2]
        detections.append({"bbox": bbox, "mask": mask_to_polygon(mask[0] > 0.5, bbox),
                           "label": classes[label - 1], "score": score})
    return detections


# ---------- Crops ----------
def crop_object(image, bbox, margin=None):
    """Cut one object with a margin, never outside the image."""
    margin = config.CROP_MARGIN if margin is None else margin
    x1, y1, x2, y2 = bbox
    mx, my = int((x2 - x1) * margin), int((y2 - y1) * margin)
    return image.crop((max(0, x1 - mx), max(0, y1 - my),
                       min(image.width, x2 + mx), min(image.height, y2 + my)))


def make_crops(image, detections, margin=None):
    """One crop per detection, same order."""
    return [crop_object(image, d["bbox"], margin) for d in detections]


# ---------- Classifier ----------
def preprocess_for_classifier(crops, size=224):
    """List of PIL crops -> batch [N, 3, size, size]. Same as evaluation_transform in the notebook
    (the whole crop is resized, no center crop)."""
    import torch
    from torchvision.transforms import v2

    transform = v2.Compose([
        v2.ToImage(),
        v2.Resize((size, size), antialias=True),
        v2.ToDtype(torch.float32, scale=True),
        v2.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])
    return torch.stack([transform(c.convert("RGB")) for c in crops])
