from sqlalchemy import Column, Integer, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class Report(Base, TimestampMixin):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False, unique=True, index=True)
    western = Column(JSON, nullable=True)
    tcm = Column(JSON, nullable=True)
    prescription = Column(JSON, nullable=True)
    red_flags = Column(JSON, nullable=True, default=list)

    session = relationship("Session", back_populates="report")
    feedback = relationship("HITLFeedback", back_populates="report", uselist=False, lazy="selectin", cascade="all, delete-orphan")
