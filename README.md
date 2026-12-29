# BagGuard AI

**AI-Powered X-Ray Baggage Detection, Segmentation & Classification System**

BagGuard AI is an intelligent baggage inspection system that analyzes X-ray images using two deep learning models. It detects and segments objects using Mask R-CNN, then classifies each detected object using ResNet50 + CBAM.

## Project Setup

### 1. Model Weights

Place the trained model checkpoints inside the `models/` directory:

- `models/maskrcnn_best.pt` — Trained Mask R-CNN ResNet50 FPN V2.
- `models/03_resnet50_cbam_stage2_best.pt` — ResNet50 + CBAM Stage 2 classifier checkpoint.

**Note:** Model weights are not included in this repository because of their large file sizes. They must be copied or downloaded separately.

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the Application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

Both models are loaded once when Flask starts. Missing or incompatible checkpoints generate clear startup errors instead of fake predictions.

---

## AI Processing Pipeline

```text
X-ray Image
     |
     v
Mask R-CNN
     |
     v
Object Detection & Segmentation
     |
     v
Bounding Box Extraction
     |
     v
Object Cropping
     |
     v
ResNet50 + CBAM
     |
     v
Softmax Probabilities
     |
     v
Top-1 Prediction + Confidence + Top-3
     |
     v
Results Displayed in UI
```

### 1. Object Detection & Segmentation

Mask R-CNN identifies objects and returns:

- Bounding Boxes.
- Segmentation Masks.
- Detector Labels.
- Detection Confidence Scores.

### 2. Object Cropping

A separate crop is generated for each detected object.

- Crops are extracted from the original X-ray image.
- A configurable margin (`CROP_MARGIN`) is added around each object.
- Surrounding X-ray pixels are preserved to provide additional visual context.

### 3. Object Classification

Each crop is passed to the ResNet50 + CBAM classifier.

- All crops are processed in a single batch.
- Detection order is preserved.
- Softmax probabilities are calculated.
- Top-1 prediction, confidence, and Top-3 predictions are returned.

**Important:** The classification model's predicted label and confidence are displayed in the UI. The original Mask R-CNN detector label is retained separately for comparison and review.

### 4. Review Logic

An object is marked as `needs_review` when:

- The detector label and classifier prediction disagree.
- Classification confidence is below `REVIEW_THRESHOLD`.

---

## Classification Model Configuration

The classifier architecture and preprocessing follow `03_Classifiers_Attention.ipynb`.

| Parameter | Configuration |
|---|---|
| Architecture | ResNet50 + CBAM |
| Input Size | 224 × 224 |
| Color Space | RGB |
| Normalization | ImageNet |
| Output | Top-1 + Confidence + Top-3 |

### Evaluation Transform

1. Convert the image to RGB.
2. Resize the entire image to `224 × 224`.
3. Convert pixel values to `[0, 1]`.
4. Apply ImageNet normalization.

No Center Crop is applied.

```python
mean = (0.485, 0.456, 0.406)
std  = (0.229, 0.224, 0.225)
```

### Checkpoint Structure

The classifier checkpoint contains:

- `model_state_dict`
- `class_names`
- `backbone_name`
- `number_of_classes`
- `image_size`

---

## Configuration (`config.py`)

| Parameter | Description |
|---|---|
| `DETECTOR_WEIGHTS` | Mask R-CNN checkpoint path. |
| `CLASSIFIER_WEIGHTS` | ResNet50 + CBAM checkpoint path. |
| `CROP_MARGIN` | Crop margin (default: 10%). |
| `DETECTION_THRESHOLD` | Minimum detection confidence. |
| `REVIEW_THRESHOLD` | Classification review threshold. |
| `USE_DUMMY_CLASSIFIER` | Enables or disables the dummy classifier. |

Production configuration:

```python
USE_DUMMY_CLASSIFIER = False
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/inspection/analyze` | Upload and analyze an X-ray image (`image` field). |
| GET | `/api/inspection/{id}` | Retrieve inspection results. |
| GET | `/api/inspection/{id}/image` | Retrieve the original image. |
| GET | `/api/inspection/{id}/crop/{object_id}` | Retrieve an individual object crop. |
| GET | `/api/inspection/{id}/report.png` | Generate the annotated inspection report. |
| POST | `/api/inspection/{id}/decision` | Submit the operator's inspection decision. |

---

## Technology Stack

- Python
- Flask
- PyTorch
- Torchvision
- Mask R-CNN
- ResNet50 + CBAM
- OpenCV
- PIL
- HTML, CSS, JavaScript

---

## Project Workflow

1. The operator uploads an X-ray baggage image.
2. Mask R-CNN detects and segments objects.
3. Each object is cropped with surrounding image context.
4. ResNet50 + CBAM classifies all extracted crops.
5. Predictions and confidence scores are displayed in the UI.
6. Objects requiring additional inspection are flagged.
7. The operator submits an inspection decision.