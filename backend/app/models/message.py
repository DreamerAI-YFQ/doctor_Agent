from sqlalchemy import Column, Integer, String, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship

from app.models.base import Base, TimestampMixin


class Message(Base, TimestampMixin):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=False, index=True)
    role = Column(String(20), nullable=False)
    agent_name = Column(String(50), nullable=True)
    content = Column(Text, nullable=True)
    media_keys = Column(JSON, nullable=True, default=list)

    session = relationship("Session", back_populates="messages")
