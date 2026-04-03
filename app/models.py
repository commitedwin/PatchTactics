from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Patch(Base):
    __tablename__ = "patches"

    id = Column(Integer, primary_key=True, index=True)
    version = Column(String, unique=True, nullable=False)  # e.g. "26.07"
    created_at = Column(DateTime, default=datetime.utcnow)

    unit_stats = relationship("UnitStat", back_populates="patch")


class UnitStat(Base):
    __tablename__ = "unit_stats"

    id = Column(Integer, primary_key=True, index=True)
    patch_id = Column(Integer, ForeignKey("patches.id"), nullable=False)
    unit_name = Column(String, nullable=False)
    cost = Column(Integer, nullable=False)
    games_played = Column(Integer, default=0)
    avg_placement = Column(Float, default=0.0)
    win_rate = Column(Float, default=0.0)  # % of games top 4

    patch = relationship("Patch", back_populates="unit_stats")

    __table_args__ = (
        UniqueConstraint("patch_id", "unit_name", name="uq_patch_unit"),
    )