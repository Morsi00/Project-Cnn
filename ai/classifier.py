"""Real ResNet50 + CBAM classifier adapter, matching the training Notebook."""
import config
from .preprocessing import preprocess_for_classifier


def load_classifier(path, device):
    """Load the exact stage-2 checkpoint format saved by the training Notebook."""
    import torch
    from .cbam_model import ClassifierWithAttention

    if not path.is_file():
        raise FileNotFoundError(
            f"Trained classifier checkpoint not found: {path}. "
            "Copy 03_resnet50_cbam_stage2_best.pt into the models folder."
        )

    # Notebook checkpoint contains tensors and primitive metadata; weights_only is sufficient.
    checkpoint = torch.load(path, map_location=device, weights_only=True)
    if not isinstance(checkpoint, dict) or not isinstance(checkpoint.get("model_state_dict"), dict):
        raise ValueError(
            "Unsupported classifier checkpoint. Expected the Notebook checkpoint "
            "containing 'model_state_dict'."
        )

    classes = checkpoint.get("class_names")
    if not isinstance(classes, (list, tuple)) or list(classes) != config.CLASSES:
        raise ValueError(
            "Classifier class order differs from config.CLASSES. "
            "Keep the exact class_names order from the training Notebook."
        )

    backbone_name = checkpoint.get("backbone_name", "resnet50")
    if backbone_name != "resnet50":
        raise ValueError(f"Unsupported classifier backbone: {backbone_name}")
    image_size = int(checkpoint.get("image_size", config.CLASSIFIER_IMAGE_SIZE))
    number_of_classes = int(checkpoint.get("number_of_classes", len(classes)))
    if number_of_classes != len(classes):
        raise ValueError("Checkpoint number_of_classes does not match class_names")

    model = ClassifierWithAttention(
        backbone_name=backbone_name,
        number_of_classes=number_of_classes,
        pretrained=False,
    )
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    model = model.to(device).eval()
    return model, list(classes), image_size


class Classifier:
    def __init__(self):
        if config.USE_DUMMY_CLASSIFIER:
            from models.classification import ClassificationModel
            self.dummy = ClassificationModel()
            self.is_dummy = True
            return

        import torch
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model, self.classes, self.size = load_classifier(
            config.CLASSIFIER_WEIGHTS, self.device
        )
        self.is_dummy = False

    def predict(self, crops):
        """Return one top-1 label and top-3 probabilities for each crop, in input order."""
        if not crops:
            return []
        if self.is_dummy:
            return self.dummy.predict(crops)

        import torch
        batch = preprocess_for_classifier(crops, self.size).to(self.device)
        with torch.inference_mode():
            probabilities = self.model(batch).softmax(dim=1)
            values, indices = probabilities.topk(
                min(config.CLASSIFIER_TOP_K, probabilities.shape[1]), dim=1
            )

        results = []
        for row_values, row_indices in zip(values.cpu().tolist(), indices.cpu().tolist()):
            ranked = [[self.classes[index], float(score)]
                      for score, index in zip(row_values, row_indices)]
            results.append({
                "class_name": ranked[0][0],
                "confidence": ranked[0][1],
                "top_k": ranked,
            })
        return results
