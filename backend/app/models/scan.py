from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Scan(Base):
    __tablename__ = "scans"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    skin_health_score = Column(Integer, nullable=False, default=100)
    hair_health_score = Column(Integer, nullable=False, default=100)
    
    # Image file paths or URLs
    image_front = Column(String(255), nullable=True)
    image_left = Column(String(255), nullable=True)
    image_right = Column(String(255), nullable=True)
    image_forehead = Column(String(255), nullable=True)
    image_chin = Column(String(255), nullable=True)
    image_hairline = Column(String(255), nullable=True)
    image_top_scalp = Column(String(255), nullable=True)
    image_back_scalp = Column(String(255), nullable=True)

    user = relationship("User", back_populates="scans")
    skin_analysis = relationship("SkinAnalysis", back_populates="scan", uselist=False, cascade="all, delete-orphan")
    hair_analysis = relationship("HairAnalysis", back_populates="scan", uselist=False, cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="scan", cascade="all, delete-orphan")


class SkinAnalysis(Base):
    __tablename__ = "skin_analysis"

    scan_id = Column(Integer, ForeignKey("scans.id", ondelete="CASCADE"), primary_key=True)
    acne_conf = Column(Float, default=0.0)
    pimples_conf = Column(Float, default=0.0)
    blackheads_conf = Column(Float, default=0.0)
    whiteheads_conf = Column(Float, default=0.0)
    pigmentation_conf = Column(Float, default=0.0)
    dark_spots_conf = Column(Float, default=0.0)
    tanning_conf = Column(Float, default=0.0)
    redness_conf = Column(Float, default=0.0)
    pores_conf = Column(Float, default=0.0)
    wrinkles_conf = Column(Float, default=0.0)
    uneven_conf = Column(Float, default=0.0)
    bounding_boxes = Column(Text, default="[]")  # JSON string
    heatmap_data = Column(Text, nullable=True)   # Relative URL path or Base64

    scan = relationship("Scan", back_populates="skin_analysis")


class HairAnalysis(Base):
    __tablename__ = "hair_analysis"

    scan_id = Column(Integer, ForeignKey("scans.id", ondelete="CASCADE"), primary_key=True)
    dandruff_severity = Column(String(20), default="None")
    thinning_severity = Column(String(20), default="None")
    loss_severity = Column(String(20), default="None")
    dryness_severity = Column(String(20), default="None")
    oily_scalp_severity = Column(String(20), default="None")
    split_ends_severity = Column(String(20), default="None")
    receding_severity = Column(String(20), default="None")

    dandruff_conf = Column(Float, default=0.0)
    thinning_conf = Column(Float, default=0.0)
    loss_conf = Column(Float, default=0.0)
    dryness_conf = Column(Float, default=0.0)
    oily_scalp_conf = Column(Float, default=0.0)
    split_ends_conf = Column(Float, default=0.0)
    receding_conf = Column(Float, default=0.0)

    scan = relationship("Scan", back_populates="hair_analysis")
