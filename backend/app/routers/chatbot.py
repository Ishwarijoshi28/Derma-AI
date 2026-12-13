from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.scan import Scan
from app.schemas.recommendation import ChatRequest, ChatResponse
from app.services.auth_service import get_current_user
from app.services.chatbot_service import generate_chat_response

router = APIRouter(prefix="/api/chatbot", tags=["AI Chatbot"])

@router.post("/message", response_model=ChatResponse)
def send_chat_message(
    req: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Answers patient questions using Groq API + DuckDuckGo search with automatic offline fallback."""
    user_profile = {
        "username": current_user.username,
        "age": current_user.age,
        "skin_type": current_user.skin_type,
        "hair_type": current_user.hair_type,
        "gender": current_user.gender
    }

    latest_scan_data = None
    if req.scan_id:
        scan = db.query(Scan).filter(Scan.id == req.scan_id, Scan.user_id == current_user.id).first()
    else:
        scan = db.query(Scan).filter(Scan.user_id == current_user.id).order_by(Scan.created_at.desc()).first()

    if scan:
        latest_scan_data = {
            "skin_health_score": scan.skin_health_score,
            "hair_health_score": scan.hair_health_score,
            "created_at": str(scan.created_at)
        }

    reply, engine = generate_chat_response(req.message, user_profile, latest_scan_data)
    return ChatResponse(reply=reply, source=engine)
