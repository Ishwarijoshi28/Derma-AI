"""
Dr. Derma AI - Machine Learning Model Loader
Dynamically checks for trained model artifacts and loads inference runtimes.
"""

import os
import logging
from pathlib import Path
from typing import Optional, Any

logger = logging.getLogger(__name__)

MODELS_DIR = Path(__file__).resolve().parent / "models"

class ModelLoader:
    """Manages discovery and lifecycle of trained skin and hair models."""
    
    _skin_model: Optional[Any] = None
    _hair_model: Optional[Any] = None
    _skin_model_type: Optional[str] = None
    _hair_model_type: Optional[str] = None

    @classmethod
    def load_skin_model(cls) -> Optional[Any]:
        """
        Discovers and loads trained skin classification model if available.
        Checks for .onnx, .pt, or .h5 weights in models/.
        Returns None if no trained model exists (triggering baseline CV fallback).
        """
        if cls._skin_model is not None:
            return cls._skin_model

        onnx_path = MODELS_DIR / "skin_model.onnx"
        pt_path = MODELS_DIR / "skin_model.pt"

        if onnx_path.exists():
            try:
                import onnxruntime as ort
                cls._skin_model = ort.InferenceSession(str(onnx_path))
                cls._skin_model_type = "onnx"
                logger.info(f"Loaded ONNX skin model from {onnx_path}")
                return cls._skin_model
            except Exception as e:
                logger.warning(f"Failed loading ONNX skin model: {e}")

        if pt_path.exists():
            try:
                import torch
                cls._skin_model = torch.jit.load(str(pt_path))
                cls._skin_model.eval()
                cls._skin_model_type = "torch"
                logger.info(f"Loaded PyTorch TorchScript skin model from {pt_path}")
                return cls._skin_model
            except Exception as e:
                logger.warning(f"Failed loading PyTorch skin model: {e}")

        # No trained model detected - baseline fallback active
        return None

    @classmethod
    def load_hair_model(cls) -> Optional[Any]:
        """
        Discovers and loads trained hair condition model if available.
        Returns None if no trained model exists.
        """
        if cls._hair_model is not None:
            return cls._hair_model

        onnx_path = MODELS_DIR / "hair_model.onnx"
        pt_path = MODELS_DIR / "hair_model.pt"

        if onnx_path.exists():
            try:
                import onnxruntime as ort
                cls._hair_model = ort.InferenceSession(str(onnx_path))
                cls._hair_model_type = "onnx"
                logger.info(f"Loaded ONNX hair model from {onnx_path}")
                return cls._hair_model
            except Exception as e:
                logger.warning(f"Failed loading ONNX hair model: {e}")

        if pt_path.exists():
            try:
                import torch
                cls._hair_model = torch.jit.load(str(pt_path))
                cls._hair_model.eval()
                cls._hair_model_type = "torch"
                logger.info(f"Loaded PyTorch TorchScript hair model from {pt_path}")
                return cls._hair_model
            except Exception as e:
                logger.warning(f"Failed loading PyTorch hair model: {e}")

        return None

    @classmethod
    def get_model_status(cls) -> dict:
        """Returns diagnostic status of currently active model backends."""
        return {
            "skin_model": cls._skin_model_type or "heuristic_cv_baseline",
            "hair_model": cls._hair_model_type or "heuristic_cv_baseline",
            "models_dir": str(MODELS_DIR),
            "artifacts_present": [f.name for f in MODELS_DIR.glob("*") if f.is_file() and f.suffix in [".onnx", ".pt", ".pth", ".h5", ".tflite"]]
        }
