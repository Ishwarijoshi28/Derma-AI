from app.routers.auth import router as auth_router
from app.routers.users import router as users_router
from app.routers.scans import router as scans_router
from app.routers.recommendations import router as recommendations_router
from app.routers.chatbot import router as chatbot_router
from app.routers.reports import router as reports_router
from app.routers.admin import router as admin_router

__all__ = [
    "auth_router",
    "users_router",
    "scans_router",
    "recommendations_router",
    "chatbot_router",
    "reports_router",
    "admin_router",
]
