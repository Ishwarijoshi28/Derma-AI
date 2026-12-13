from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    scan_id = Column(Integer, ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(20), nullable=False)  # 'skin' or 'hair'
    problem = Column(String(100), nullable=False)
    causes = Column(Text, default="[]")          # JSON string
    to_avoid = Column(Text, default="[]")        # JSON string
    home_remedies = Column(Text, default="[]")   # JSON string
    ingredients = Column(Text, default="[]")     # JSON string
    products = Column(Text, default="{}")        # JSON string

    scan = relationship("Scan", back_populates="recommendations")
