"""Real BagGuard Mask R-CNN V2 detector, matching the training notebook."""
import config
from .preprocessing import postprocess_detections, preprocess_for_maskrcnn


def load_detector(path, device):
    """Build the exact Notebook architecture and load maskrcnn_best.pt."""
    import torch
    from torchvision.models.detection import maskrcnn_resnet50_fpn_v2
    from torchvision.models.detection.faster_rcnn import FastRCNNPredictor
    from torchvision.models.detection.mask_rcnn import MaskRCNNPredictor

    if not path.is_file():
        raise FileNotFoundError(
            f"Trained Mask R-CNN checkpoint not found: {path}. "
            "Copy maskrcnn_best.pt from the Notebook results into the models folder."
        )

    # The Notebook saves model.state_dict() directly, not a wrapped checkpoint dict.
    state_dict = torch.load(path, map_location=device, weights_only=True)
    if not isinstance(state_dict, dict):
        raise ValueError("maskrcnn_best.pt must contain a PyTorch state_dict")

    number_of_classes = len(config.CLASSES) + 1  # 12 BagGuard classes + background
    model = maskrcnn_resnet50_fpn_v2(
        weights=None,
        weights_backbone=None,
        min_size=config.DETECTOR_MIN_SIZE,
        max_size=config.DETECTOR_MAX_SIZE,
    )
    box_in_features = model.roi_heads.box_predictor.cls_score.in_features
    model.roi_heads.box_predictor = FastRCNNPredictor(
        box_in_features, num_classes=number_of_classes
    )
    mask_in_features = model.roi_heads.mask_predictor.conv5_mask.in_channels
    model.roi_heads.mask_predictor = MaskRCNNPredictor(
        mask_in_features, dim_reduced=256, num_classes=number_of_classes
    )

    # Strict loading catches architecture or class-head mismatches instead of hiding them.
    model.load_state_dict(state_dict, strict=True)
    return model.to(device).eval()


class Detector:
    def __init__(self):
        import torch
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = load_detector(config.DETECTOR_WEIGHTS, self.device)

    def predict(self, image):
        import torch
        tensor = preprocess_for_maskrcnn(image).to(self.device)
        with torch.inference_mode():
            output = self.model([tensor])[0]
        return postprocess_detections(
            output, image.width, image.height, threshold=config.DETECTION_THRESHOLD
        )
