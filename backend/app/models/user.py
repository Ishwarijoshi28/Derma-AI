from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    patient_id = Column(String(20), unique=True, nullable=False, index=True)
    age = Column(Integer, default=25)
    skin_type = Column(String(50), default="Normal")
    hair_type = Column(String(50), default="Straight")
    gender = Column(String(50), default="Not specified")
    medical_history = Column(String(500), default="")
    profile_picture = Column(String(255), nullable=True)
    email_verified = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    verification_token = Column(String(64), nullable=True)
    # Preferences compatibility: original SQLite table does not contain dark_mode/language columns.
    # Preserved as in-memory properties with safe defaults to avoid altering original database schema.
    _dark_mode = False
    _language = "en"

    @property
    def dark_mode(self) -> bool:
        return getattr(self, "_dark_mode", False)

    @dark_mode.setter
    def dark_mode(self, val):
        self._dark_mode = bool(val)

    @property
    def language(self) -> str:
        return getattr(self, "_language", "en")

    @language.setter
    def language(self, val):
        self._language = str(val) if val else "en"
    created_at = Column(DateTime, default=datetime.utcnow)

    scans = relationship("Scan", back_populates="user", cascade="all, delete-orphan")
    feedbacks = relationship("Feedback", back_populates="user", cascade="all, delete-orphan")


class PasswordReset(Base):
    __tablename__ = "password_resets"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    email = Column(String(100), nullable=False, index=True)
    token = Column(String(64), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    used = Column(Boolean, default=False)
