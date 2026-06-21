from sqlalchemy import Column, Integer, String, ForeignKey, JSON
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class HITLFeedback(Base, TimestampMixin):
    __tablename__ = "hitl_feedbacks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    report_id = Column(Integer, ForeignKey("reports.id"), nullable=False, unique=True, index=True)
    feedback_type = Column(String(20), nullable=False)
    target = Column(String(100), nullable=False)
    original = Column(JSON, nullable=True)
    corrected = Column(JSON, nullable=True)

    report = relationship("Report", back_populates="feedback")
