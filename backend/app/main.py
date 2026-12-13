import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import UPLOADS_DIR, ALLOWED_ORIGINS
from app.database import engine, Base, SessionLocal
from app.models.user import User
from app.services.auth_service import get_password_hash
from app.routers import (
    auth_router,
    users_router,
    scans_router,
    recommendations_router,
    chatbot_router,
    reports_router,
    admin_router,
)

# Initialize database tables
Base.metadata.create_all(bind=engine)

# Startup seeding disabled to preserve original database untouched without inserting new accounts
def seed_initial_data():
    pass

seed_initial_data()

app = FastAPI(
    title="Dr.Derma - Intelligent AI Skin & Hair Analysis API",
    description="RESTful API for intelligent AI multi-angle skin and hair biomarker analysis, personalized routines, and chatbot.",
    version="2.0.0"
)

# Configure CORS for restricted frontend origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

# Mount static uploads directory for serving scan and heatmap images
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")

# Include Routers
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(scans_router)
app.include_router(recommendations_router)
app.include_router(chatbot_router)
app.include_router(reports_router)
app.include_router(admin_router)

@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": "Dr.Derma Backend",
        "version": "2.0.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
