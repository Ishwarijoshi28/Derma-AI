from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from datetime import datetime
from app.schemas.recommendation import RecommendationItemResponse

class BoundingBox(BaseModel):
    x: int
    y: int
    w: int
    h: int
    class_name: str
    confidence: float

class SkinAnalysisResponse(BaseModel):
    acne_conf: float = 0.0
    pimples_conf: float = 0.0
    blackheads_conf: float = 0.0
    whiteheads_conf: float = 0.0
    pigmentation_conf: float = 0.0
    dark_spots_conf: float = 0.0
    tanning_conf: float = 0.0
    redness_conf: float = 0.0
    pores_conf: float = 0.0
    wrinkles_conf: float = 0.0
    uneven_conf: float = 0.0
    bounding_boxes: List[Dict[str, Any]] = []
    heatmap_data: Optional[str] = None

class HairConditionDetail(BaseModel):
    confidence: float = 0.0
    severity: str = "None"

class HairAnalysisResponse(BaseModel):
    dandruff: HairConditionDetail
    thinning: HairConditionDetail
    loss: HairConditionDetail
    dryness: HairConditionDetail
    oily_scalp: HairConditionDetail
    split_ends: HairConditionDetail
    receding_hairline: HairConditionDetail

class ScanSummaryResponse(BaseModel):
    id: int
    user_id: int
    created_at: datetime
    skin_health_score: int
    hair_health_score: int
    image_front: Optional[str] = None
    image_top_scalp: Optional[str] = None

    class Config:
        from_attributes = True

class ScanDetailResponse(BaseModel):
    id: int
    user_id: int
    created_at: datetime
    skin_health_score: int
    hair_health_score: int
    images: Dict[str, Optional[str]]
    skin_analysis: Optional[SkinAnalysisResponse] = None
    hair_analysis: Optional[HairAnalysisResponse] = None
    recommendations: List[RecommendationItemResponse] = []
    skin_model_backend: str = "heuristic_cv_baseline"
    hair_model_backend: str = "heuristic_cv_baseline"
    is_trained_ml: bool = False
    analysis_disclaimer: str = (
        "Heuristic OpenCV baseline prediction (no trained ONNX/PyTorch weights loaded). "
        "Results are non-diagnostic baseline estimates."
    )
    multi_angle_analysis: Optional[Dict[str, Any]] = None

    class Config:
        from_attributes = True
