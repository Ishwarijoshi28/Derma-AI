"""
Dr. Derma AI - Hair & Scalp Condition Predictor
Coordinates trichological diagnostics for dandruff, thinning, loss, oiliness, and dryness.
"""

import logging
import numpy as np
from typing import Dict, Any, Optional
from app.ml.model_loader import ModelLoader
from app.ml.labels import HAIR_CLASSES, calculate_severity
from app.ml.preprocessing import preprocess_image_for_model
from app.services.ai_service import analyze_hair_cv

logger = logging.getLogger(__name__)

class HairPredictor:
    """Pluggable hair and scalp inference engine."""

    def __init__(self):
        self.loader = ModelLoader
        self.last_backend: str = "heuristic_cv_baseline"
        self.last_is_trained_ml: bool = False

    def _run_trained_forward(self, model: Any, model_type: Optional[str], scalp_img: np.ndarray) -> Dict[str, Dict[str, Any]]:
        """Executes forward pass on loaded ONNX/TorchScript hair model and maps to HAIR_CLASSES."""
        tensor_hwc = preprocess_image_for_model(scalp_img, target_size=(224, 224), normalize_imagenet=True)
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
            raise ValueError(f"Unsupported hair model runtime: {model_type}")

        if len(scores) < len(HAIR_CLASSES):
            raise ValueError(f"Hair model returned {len(scores)} outputs; expected {len(HAIR_CLASSES)}")
        if np.any(scores < 0.0) or np.any(scores > 1.0):
            scores = 1.0 / (1.0 + np.exp(-np.clip(scores, -20.0, 20.0)))

        results: Dict[str, Dict[str, Any]] = {}
        for idx, cond in enumerate(HAIR_CLASSES):
            conf = round(float(np.clip(scores[idx], 0.0, 1.0)), 4)
            results[cond] = {"confidence": conf, "severity": calculate_severity(conf)}
        return results

    def predict(
        self, images: Dict[str, Optional[np.ndarray]]
    ) -> Dict[str, Dict[str, Any]]:
        """
        Executes prediction on scalp and hairline imagery.
        Tracks whether trained ONNX/Torch weights or heuristic CV baseline produced the output.
        """
        scalp_img = images.get("top_scalp")
        if scalp_img is None:
            scalp_img = images.get("hairline")
        if scalp_img is None:
            scalp_img = images.get("front")
        if scalp_img is None or scalp_img.size == 0:
            self.last_backend = "heuristic_cv_baseline"
            self.last_is_trained_ml = False
            return {
                cond: {"confidence": 0.0, "severity": "None"}
                for cond in HAIR_CLASSES
            }

        model = self.loader.load_hair_model()

        if model is not None:
            try:
                ml_results = self._run_trained_forward(model, self.loader._hair_model_type, scalp_img)
                self.last_backend = self.loader._hair_model_type or "trained_ml"
                self.last_is_trained_ml = True
                return ml_results
            except Exception as exc:
                logger.warning("Trained hair model inference failed; falling back to heuristic CV: %s", exc)

        self.last_backend = "heuristic_cv_baseline"
        self.last_is_trained_ml = False
        return analyze_hair_cv(scalp_img)

# Singleton instance
hair_predictor = HairPredictor()
