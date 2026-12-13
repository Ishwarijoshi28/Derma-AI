"""
Dr. Derma AI - Machine Learning Package
Pluggable inference architecture for skin and hair diagnostic pipelines.
"""

from app.ml.labels import (
    SKIN_CLASSES,
    HAIR_CLASSES,
    BBOX_CLASSES,
    SEVERITY_LEVELS,
    calculate_severity,
    SKIN_TO_DB_MAP,
    HAIR_TO_DB_MAP
)
from app.ml.preprocessing import preprocess_image_for_model
from app.ml.model_loader import ModelLoader
from app.ml.skin_predictor import SkinPredictor, skin_predictor
from app.ml.hair_predictor import HairPredictor, hair_predictor

__all__ = [
    "SKIN_CLASSES",
    "HAIR_CLASSES",
    "BBOX_CLASSES",
    "SEVERITY_LEVELS",
    "calculate_severity",
    "SKIN_TO_DB_MAP",
    "HAIR_TO_DB_MAP",
    "preprocess_image_for_model",
    "ModelLoader",
    "SkinPredictor",
    "skin_predictor",
    "HairPredictor",
    "hair_predictor"
]
