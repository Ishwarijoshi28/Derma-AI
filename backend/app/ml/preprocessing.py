"""
Dr. Derma AI - Machine Learning Preprocessing Utilities
Prepares raw images for model inference and feature extraction.
"""

import cv2
import numpy as np
from typing import Tuple, Optional
from app.services.ai_service import (
    enhance_image_quality,
    normalize_lighting,
    get_adaptive_skin_mask,
    assess_image_quality
)

def preprocess_image_for_model(
    img: np.ndarray,
    target_size: Tuple[int, int] = (224, 224),
    normalize_imagenet: bool = True
) -> np.ndarray:
    """
    Standard preprocessing for deep learning classification networks (e.g. ResNet, MobileNet, EfficientNet).
    
    Args:
        img: Input BGR numpy image.
        target_size: Target (width, height) tuple for network input.
        normalize_imagenet: If True, applies standard ImageNet mean and std dev scaling.
        
    Returns:
        float32 numpy array ready for tensor conversion [H, W, C] with RGB ordering.
    """
    if img is None or img.size == 0:
        return np.zeros((target_size[1], target_size[0], 3), dtype=np.float32)

    # 1. Enhance and compensate lighting
    enhanced = enhance_image_quality(img)
    normalized = normalize_lighting(enhanced)

    # 2. Convert BGR to RGB
    rgb = cv2.cvtColor(normalized, cv2.COLOR_BGR2RGB)

    # 3. Resize to target dimension
    resized = cv2.resize(rgb, target_size, interpolation=cv2.INTER_AREA)

    # 4. Normalize to float [0.0, 1.0]
    tensor_data = resized.astype(np.float32) / 255.0

    if normalize_imagenet:
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        tensor_data = (tensor_data - mean) / std

    return tensor_data

def preprocess_skin_patch(img: np.ndarray, mask: Optional[np.ndarray] = None) -> np.ndarray:
    """Extracts isolated skin regions using the adaptive skin mask."""
    if mask is None:
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        mask = get_adaptive_skin_mask(hsv)
    return cv2.bitwise_and(img, img, mask=mask)
