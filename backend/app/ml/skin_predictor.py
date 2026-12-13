"""
Dr. Derma AI - Skin Condition Predictor
Coordinates skin biomarker classification, bounding box detection, and heatmap generation.
"""

import logging
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from app.ml.model_loader import ModelLoader
from app.ml.labels import SKIN_CLASSES
from app.ml.preprocessing import preprocess_image_for_model
from app.services.ai_service import analyze_skin_cv

logger = logging.getLogger(__name__)

class SkinPredictor:
    """Pluggable skin inference engine."""

    def __init__(self):
        self.loader = ModelLoader
        self.last_backend: str = "heuristic_cv_baseline"
        self.last_is_trained_ml: bool = False

    def _run_trained_forward(self, model: Any, model_type: Optional[str], front_img: np.ndarray) -> Dict[str, float]:
        """Executes forward pass on loaded ONNX/TorchScript model and maps to SKIN_CLASSES."""
        tensor_hwc = preprocess_image_for_model(front_img, target_size=(224, 224), normalize_imagenet=True)
        tensor_nchw = np.transpose(tensor_hwc, (2, 0, 1))[None, ...].astype(np.float32)

        if model_type == "onnx":
            input_name = model.get_inputs()[0].name
            outputs = model.run(None, {input_name: tensor_nchw})[0]
            scores = np.asarray(outputs).reshape(-1)
        elif model_type == "torch":
            import torch
            with torch.no_grad():
                out = model(torch.from_numpy(tensor_nchw))
                scores = out.detach().cpu().numpy().reshape(-1)
        else:
            raise ValueError(f"Unsupported skin model runtime: {model_type}")

        if len(scores) < len(SKIN_CLASSES):
            raise ValueError(f"Skin model returned {len(scores)} outputs; expected {len(SKIN_CLASSES)}")
        if np.any(scores < 0.0) or np.any(scores > 1.0):
            scores = 1.0 / (1.0 + np.exp(-np.clip(scores, -20.0, 20.0)))

        return {
            cls_name: round(float(np.clip(scores[idx], 0.0, 1.0)), 4)
            for idx, cls_name in enumerate(SKIN_CLASSES)
        }

    def predict(
        self, images: Dict[str, Optional[np.ndarray]]
    ) -> Tuple[Dict[str, float], List[Dict[str, Any]], Optional[np.ndarray]]:
        """
        Executes prediction on multi-angle facial imagery.
        Tracks whether trained ONNX/Torch weights or heuristic CV baseline produced the output.
        """
        front_img = images.get("front")
        if front_img is None or front_img.size == 0:
            self.last_backend = "heuristic_cv_baseline"
            self.last_is_trained_ml = False
            empty_metrics = {cls_name: 0.0 for cls_name in SKIN_CLASSES}
            return empty_metrics, [], None

        model = self.loader.load_skin_model()
        cv_metrics, bounding_boxes, heatmap_img = analyze_skin_cv(front_img)

        if model is not None:
            try:
                ml_metrics = self._run_trained_forward(model, self.loader._skin_model_type, front_img)
                self.last_backend = self.loader._skin_model_type or "trained_ml"
                self.last_is_trained_ml = True
                return ml_metrics, bounding_boxes, heatmap_img
            except Exception as exc:
                logger.warning("Trained skin model inference failed; falling back to heuristic CV: %s", exc)

        self.last_backend = "heuristic_cv_baseline"
        self.last_is_trained_ml = False
        return cv_metrics, bounding_boxes, heatmap_img

# Singleton instance
skin_predictor = SkinPredictor()
