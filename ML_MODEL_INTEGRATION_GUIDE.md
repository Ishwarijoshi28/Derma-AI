# Dr. Derma AI — Machine Learning Model Handoff & Integration Specification

**Document Version:** 2.0.0  
**Target Audience:** ML Engineering / Model Training Team  
**System Architecture:** FastAPI Backend (Python 3.11) + React 18 SPA Frontend + SQLite Database  
**Author:** Application & Integration Engineering  

---

## 1. Executive Summary & Purpose

This document provides the complete integration specification and API contracts required for training and delivering new Deep Learning models (Skin Biomarker Detection, Hair & Scalp Condition Diagnostics, and Lesion Localization) into the Dr. Derma AI platform.

The application architecture has been designed with a decoupled **ML Integration Package** (`backend/app/ml/` containing `SkinPredictor`, `HairPredictor`, `ModelLoader`, `preprocessing.py`, and `labels.py`). The model training team can train models independently (using PyTorch, TensorFlow, or ONNX) and deliver them as serialized artifacts. The application will ingest these models through standardized input/output signatures without requiring alterations to the frontend UI, API routes, or database schema.

---

## 2. Input Specifications (What the Application Provides to the Model)

### 2.1 Multi-Angle Image Inputs
The client application captures and passes up to 5 multi-angle perspectives per diagnostic session:

| Perspective Key | Required? | Primary Diagnostic Role | Target Anatomical Region |
| :--- | :---: | :--- | :--- |
| `front` | **Yes (Mandatory)** | Primary facial biomarkers, general skin score, acne, spots, wrinkles | Full face, forehead to chin |
| `left` | Optional | Lateral cheek lesions, jawline acne, temporal texture | Left cheek & lateral jawline |
| `right` | Optional | Lateral cheek lesions, jawline acne, temporal texture | Right cheek & lateral jawline |
| `hairline` | Optional | Frontal hairline recession, forehead-hair boundary | Front hairline & temples |
| `top_scalp` | Optional | Crown thinning, diffuse alopecia, dandruff, sebum reflection | Top crown & vertex of scalp |

### 2.2 Image Format & In-Memory Representation
When passed to the model inference layer:
- **Type:** `numpy.ndarray` (OpenCV BGR standard)
- **Channels:** 3 (Blue, Green, Red)
- **Data Type:** `uint8` (values 0–255)
- **Resolution:** Resized with aspect ratio preserved to a maximum bounding box of `1280 x 1280` pixels.
- **Orientation:** Upright, standard EXIF-oriented portrait/selfie.

### 2.3 Current Standard Preprocessing Pipeline
The backend provides a standardized preprocessing pipeline in `app.services.ai_service`:
1. **Denoising:** `cv2.fastNlMeansDenoisingColored(img, None, 10, 10, 7, 21)`
2. **Contrast & Color Normalization:** Conversion to LAB color space; CLAHE applied to L-channel (`clipLimit=2.0, tileGridSize=(8,8)`), followed by conversion back to BGR.
3. **Lighting Compensation:** Histogram equalization on luminance channel to compensate for uneven selfie illumination.
4. **Adaptive Skin Segmentation:** Multi-band HSV thresholding covering Fitzpatrick phototypes I through VI:
   - Low luminance ($V < 100$): $H \in [0, 25], S \in [15, 150], V \in [50, 180]$
   - High luminance ($V > 180$): $H \in [0, 25], S \in [25, 180], V \in [80, 255]$
   - Mid luminance ($100 \le V \le 180$): $H \in [0, 25], S \in [20, 170], V \in [70, 255]$

*Note: The ML model may either consume the preprocessed BGR numpy array directly or implement its own model-specific normalization (e.g., ImageNet mean/std normalization for PyTorch `torchvision.transforms`).*

---

## 3. Output Specifications & Class Taxonomy (What the Model Must Return)

### 3.1 Skin Biomarker Classification (11 Classes)
The model must output a floating-point confidence score in the range `[0.0, 1.0]` for each of the following **exact 11 class keys**:

| Internal Class Key | API Response Field | Frontend Label | Definition / Clinical Correlate |
| :--- | :--- | :--- | :--- |
| `"Acne"` | `acne_conf` | Acne Lesions | Inflammatory papules, pustules, cysts |
| `"Pimples"` | `pimples_conf` | Pimples | Acute surface pustules and comedones |
| `"Blackheads"` | `blackheads_conf` | Blackheads | Open comedones with oxidized sebum |
| `"Whiteheads"` | `whiteheads_conf` | Whiteheads | Closed comedones |
| `"Pigmentation"` | `pigmentation_conf` | Hyperpigmentation | Melasma, diffuse melanin patches |
| `"Dark Spots"` | `dark_spots_conf` | Dark Spots | Post-inflammatory hyperpigmentation, lentigines |
| `"Tanning"` | `tanning_conf` | UV Tanning | Photo-induced melanin darkening |
| `"Redness"` | `redness_conf` | Redness & Irritation | Erythema, rosacea, acute vascular flush |
| `"Open Pores"` | `pores_conf` | Open Pores | Dilated follicular openings (>0.2mm) |
| `"Wrinkles"` | `wrinkles_conf` | Wrinkles & Fine Lines | Glabellar, forehead lines, periorbital rhytids |
| `"Uneven Skin Tone"` | `uneven_conf` | Uneven Skin Tone | Spatial chromatic variance of facial epidermis |

### 3.2 Hair & Scalp Condition Diagnostics (7 Classes)
The model must output confidence scores `[0.0, 1.0]` and categorized severity levels for the following **exact 7 conditions**:

| Internal Condition Key | API Response Field | Frontend Label | Severity Levels Allowed |
| :--- | :--- | :--- | :--- |
| `"Dandruff"` | `dandruff` | Dandruff | `"None"`, `"Mild"`, `"Moderate"`, `"Severe"` |
| `"Hair Thinning"` | `thinning` | Thinning | `"None"`, `"Mild"`, `"Moderate"`, `"Severe"` |
| `"Hair Loss Indicators"`| `loss` | Loss | `"None"`, `"Mild"`, `"Moderate"`, `"Severe"` |
| `"Dry Hair"` | `dryness` | Dryness | `"None"`, `"Mild"`, `"Moderate"`, `"Severe"` |
| `"Oily Scalp"` | `oily_scalp` | Oily Scalp | `"None"`, `"Mild"`, `"Moderate"`, `"Severe"` |
| `"Split Ends"` | `split_ends` | Split Ends | `"None"`, `"Mild"`, `"Moderate"`, `"Severe"` |
| `"Receding Hairline"` | `receding_hairline`| Receding Hairline | `"None"`, `"Mild"`, `"Moderate"`, `"Severe"` |

#### Standard Severity Thresholds
$$\text{Severity} = \begin{cases} 
\text{"None"} & \text{if } \text{conf} < 0.15 \\
\text{"Mild"} & \text{if } 0.15 \le \text{conf} < 0.45 \\
\text{"Moderate"} & \text{if } 0.45 \le \text{conf} < 0.75 \\
\text{"Severe"} & \text{if } \text{conf} \ge 0.75 
\end{cases}$$

### 3.3 Lesion Object Detection (Bounding Boxes)
For visual localization in the frontend overlay viewer, the skin model should output a list of detected bounding boxes formatted as:
```python
{
    "x": int,            # Top-left pixel X coordinate (in input image coordinates)
    "y": int,            # Top-left pixel Y coordinate
    "w": int,            # Bounding box width in pixels
    "h": int,            # Bounding box height in pixels
    "class": str,        # Exactly one of: "Acne", "Pimple", "Wrinkle", "Dark Spot", "Pigmentation"
    "confidence": float  # Detection confidence in range [0.0, 1.0]
}
```

### 3.4 Diagnostic Heatmap / Visual Explanation
- The model may supply a diagnostic visualization as a 3-channel BGR image (`numpy.ndarray`) of the same dimensions as `front_img`, with colored gradient overlays or activation heatmaps (e.g. Grad-CAM / Attention maps).
- Standard overlay color scheme:
  - **Red / Magenta (`[120, 50, 240]` BGR):** Acne, erythema, active inflammation.
  - **Cyan (`[230, 200, 10]` BGR):** Wrinkles, fine lines, structural texture.
  - **Orange (`[20, 210, 255]` BGR):** Pigmentation, dark spots, sun damage.

---

## 4. Overall Health Scores Formulation

The application calculates two holistic health scores (0 to 100 PTS) displayed prominently on the patient dashboard. If the model outputs the confidence scores defined above, the backend applies these validated clinical weighting formulas:

### Skin Health Score (0–100)
$$\text{Skin Penalty} = \sum_{i=1}^{11} \left( \text{conf}_i \times W_i^{\text{skin}} \right)$$
$$\text{Skin Score} = \text{clamp}\left( 100 - \frac{\text{Skin Penalty}}{\sum W^{\text{skin}}} \times 100, \, 10, \, 100 \right)$$
*Weights ($W^{\text{skin}}$): Acne: 25, Pimples: 20, Wrinkles: 18, Pigmentation: 15, Redness: 15, Dark Spots: 12, Uneven: 12, Blackheads: 10, Tanning: 10, Pores: 8, Whiteheads: 8.*

### Hair Health Score (0–100)
$$\text{Hair Penalty} = \sum_{j=1}^{7} \left( \text{conf}_j \times W_j^{\text{hair}} \right)$$
$$\text{Hair Score} = \text{clamp}\left( 100 - \frac{\text{Hair Penalty}}{\sum W^{\text{hair}}} \times 100, \, 10, \, 100 \right)$$
*Weights ($W^{\text{hair}}$): Hair Loss: 30, Thinning: 25, Dandruff: 20, Receding: 20, Oily Scalp: 12, Dry Hair: 10, Split Ends: 8.*

---

## 5. Software Architecture, API Contract & Pluggable Interface

### 5.1 End-to-End Frontend ↔ Backend ↔ ML Contract
1. **Frontend → Backend (`POST /api/scans/analyze`):**
   - `Content-Type: multipart/form-data`, `Authorization: Bearer <JWT>`
   - Form fields: `front` (required image file), `left`, `right`, `hairline`, `top_scalp` (optional image files).
2. **Backend → ML (`backend/app/routers/scans.py` → `backend/app/ml/`):**
   - Decodes saved images into `images_bundle: Dict[str, Optional[np.ndarray]]` (OpenCV BGR).
   - Calls `skin_predictor.predict(images_bundle)` and `hair_predictor.predict(images_bundle)`.
3. **Backend → Frontend (`ScanDetailResponse` JSON):**
   - Returns `skin_analysis` (11 `*_conf` floats, `bounding_boxes`, `heatmap_data` URL), `hair_analysis` (7 `{confidence, severity}` objects), `skin_health_score`, `hair_health_score`, and `recommendations`.

### 5.2 Pluggable `backend/app/ml/` Package Structure
```text
backend/app/ml/
├── __init__.py          # Exports predictors, loader, preprocessing, labels
├── labels.py            # Canonical 11 SKIN_CLASSES, 7 HAIR_CLASSES, BBOX_CLASSES, DB column maps
├── preprocessing.py     # preprocess_image_for_model() -> float32 RGB [H, W, C] + ImageNet scaling
├── model_loader.py      # ModelLoader: auto-detects .onnx or .pt weights in models/
├── skin_predictor.py    # SkinPredictor.predict(images_bundle) with automatic CV baseline fallback
├── hair_predictor.py    # HairPredictor.predict(images_bundle) with automatic CV baseline fallback
└── models/              # Drop trained weight files here (skin_model.onnx/.pt, hair_model.onnx/.pt)
```

### 5.3 How to Deliver & Plug In Trained Models
1. **Artifact formats supported by `ModelLoader`:**
   - **ONNX (`.onnx`):** Recommended for cross-platform CPU/GPU execution via `onnxruntime` (`skin_model.onnx`, `hair_model.onnx`). Install `onnxruntime>=1.17.0` if running `.onnx` weights.
   - **PyTorch TorchScript (`.pt`):** Export via `torch.jit.trace` / `torch.jit.script` (`skin_model.pt`, `hair_model.pt`). Requires `torch` installed.
2. **Placement:** Place trained weight files inside `backend/app/ml/models/`.
3. **Forward Pass Integration (Already Wired):** `SkinPredictor._run_trained_forward()` (`backend/app/ml/skin_predictor.py`) and `HairPredictor._run_trained_forward()` (`backend/app/ml/hair_predictor.py`) preprocess images via `preprocess_image_for_model()` (`[1, 3, 224, 224]` RGB float32 ImageNet-normalized), run the `.onnx`/`.pt` forward pass, apply sigmoid if logits are outside `[0, 1]`, and map outputs cleanly to `SKIN_CLASSES` (11 classes) and `HAIR_CLASSES` (7 classes).
4. **Automatic Fallback & Honest Provenance:** When no weight files exist in `backend/app/ml/models/`, both predictors execute the heuristic OpenCV baseline (`app.services.ai_service`) and explicitly set `is_trained_ml = False` (`skin_model_backend = "heuristic_cv_baseline"`) in API responses and clinical reports.

---

## 6. Model Evaluation & Benchmark Standards

The ML team can evaluate models using the project benchmark suite:
```bash
python model_evaluation.py
```
**Acceptance Targets for Phase 2 Model:**
- **Acne Detection Accuracy:** $\ge 85\%$
- **Wrinkles Detection R² Score:** $\ge 0.70$
- **Pigmentation / Spots Detection Accuracy:** $\ge 80\%$
- **Dandruff Detection R² Score:** $\ge 0.70$
- **Hair Thinning Detection Accuracy:** $\ge 75\%$
- **Inference Latency:** $< 1.5$ seconds per multi-angle scan batch on standard CPU.

---

## 7. Contact & Assistance
For questions regarding API contracts, request payloads, or integration hooks, contact the Application & Integration Engineering team.
