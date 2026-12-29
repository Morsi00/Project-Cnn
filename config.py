from pathlib import Path

BASE_DIR = Path(__file__).parent
UPLOAD_DIR = BASE_DIR / "uploads"
DB_PATH = BASE_DIR / "bagguard.db"
MODELS_DIR = BASE_DIR / "models"
CLASSIFIER_WEIGHTS = MODELS_DIR / "03_resnet50_cbam_stage2_best.pt"
CLASSIFIER_IMAGE_SIZE = 224
CLASSIFIER_TOP_K = 3
DETECTOR_WEIGHTS = MODELS_DIR / "maskrcnn_best.pt"
DETECTOR_MIN_SIZE = 512
DETECTOR_MAX_SIZE = 800

DETECTION_THRESHOLD = 0.50
REVIEW_THRESHOLD = 0.80
CROP_MARGIN = 0.10

# Must exactly match the class-id order used while training both models.
CLASSES = ["Baton", "Bullet", "Gun", "Hammer", "HandCuffs", "Knife",
           "Lighter", "Pliers", "Powerbank", "Scissors", "Sprayer", "Wrench"]

STATUS = {
    "Baton": "Dangerous", "Bullet": "Dangerous", "Gun": "Dangerous",
    "Knife": "Dangerous", "Scissors": "Dangerous",
    "Hammer": "Suspicious", "HandCuffs": "Suspicious", "Lighter": "Suspicious",
    "Pliers": "Suspicious", "Sprayer": "Suspicious", "Wrench": "Suspicious",
    "Powerbank": "Safe",
}
STATUS_LEVELS = ["Safe", "Suspicious", "Dangerous"]
COLORS = {"Dangerous": "#ffb4ab", "Suspicious": "#adc6ff", "Safe": "#38bdf8"}

# Both models are loaded from their trained Notebook checkpoints.
# Set True only when intentionally testing the old demo classifier.
USE_DUMMY_CLASSIFIER = False
