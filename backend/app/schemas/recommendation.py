from pydantic import BaseModel
from typing import List, Dict, Any, Optional, Union

class RecommendationItemResponse(BaseModel):
    category: str
    problem: str
    causes: List[str] = []
    to_avoid: List[str] = []
    home_remedies: List[str] = []
    ingredients: List[str] = []
    products: Union[Dict[str, Any], List[Any]] = {}

class RoutineStep(BaseModel):
    step: int
    time: Optional[str] = None
    day: Optional[str] = None
    category: str
    product: Dict[str, Any]
    instruction: str

class RoutineResponse(BaseModel):
    morning: List[RoutineStep]
    night: List[RoutineStep]
    weekly: List[RoutineStep]
    focus_areas: List[str]

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default"
    scan_id: Optional[int] = None

class ChatResponse(BaseModel):
    reply: str
    source: str  # "groq" or "offline_kb"

class FeedbackCreate(BaseModel):
    rating: int = 5
    message: str

class FeedbackResponse(BaseModel):
    id: int
    user_id: Optional[int]
    username: Optional[str]
    rating: int
    message: str
    created_at: Any

class AnalyticsSummaryResponse(BaseModel):
    total_users: int
    total_scans: int
    avg_skin_score: float
    avg_hair_score: float
    model_accuracy: float
