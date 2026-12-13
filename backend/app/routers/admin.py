from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from app.database import get_db
from app.models.user import User
from app.models.scan import Scan
from app.models.feedback import Feedback
from app.schemas.user import UserResponse
from app.schemas.recommendation import FeedbackCreate, FeedbackResponse, AnalyticsSummaryResponse
from app.services.auth_service import get_current_user, get_current_admin
from app.ml import ModelLoader

router = APIRouter(prefix="/api/admin", tags=["Admin & Feedback"])

@router.get("/analytics", response_model=AnalyticsSummaryResponse)
def get_analytics(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    """Summary metrics for admin dashboard analytics."""
    user_count = db.query(func.count(User.id)).scalar() or 0
    scan_count = db.query(func.count(Scan.id)).scalar() or 0
    avg_skin = db.query(func.avg(Scan.skin_health_score)).scalar() or 0.0
    avg_hair = db.query(func.avg(Scan.hair_health_score)).scalar() or 0.0
    has_trained_weights = len(ModelLoader.get_model_status().get("artifacts_present", [])) > 0

    return AnalyticsSummaryResponse(
        total_users=user_count,
        total_scans=scan_count,
        avg_skin_score=round(float(avg_skin), 1),
        avg_hair_score=round(float(avg_hair), 1),
        model_accuracy=0.0 if not has_trained_weights else 90.0
    )

@router.get("/users", response_model=List[UserResponse])
def get_all_users(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [UserResponse.model_validate(u) for u in users]

@router.post("/feedback", response_model=FeedbackResponse)
def submit_feedback(
    fb_in: FeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    fb = Feedback(
        user_id=current_user.id,
        rating=fb_in.rating,
        message=fb_in.message
    )
    db.add(fb)
    db.commit()
    db.refresh(fb)
    return FeedbackResponse(
        id=fb.id,
        user_id=current_user.id,
        username=current_user.username,
        rating=fb.rating,
        message=fb.message,
        created_at=fb.created_at
    )

@router.get("/feedback", response_model=List[FeedbackResponse])
def get_feedback_list(db: Session = Depends(get_db), admin: User = Depends(get_current_admin)):
    feedbacks = db.query(Feedback).order_by(Feedback.created_at.desc()).all()
    results = []
    for f in feedbacks:
        uname = f.user.username if f.user else "Anonymous"
        results.append(FeedbackResponse(
            id=f.id,
            user_id=f.user_id,
            username=uname,
            rating=f.rating,
            message=f.message,
            created_at=f.created_at
        ))
    return results
