from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
import enum

from app.models.base import Base, TimestampMixin


class SessionStatus(str, enum.Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Session(Base, TimestampMixin):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    patient_name = Column(String(100), nullable=True)
    status = Column(SQLEnum(SessionStatus), nullable=False, default=SessionStatus.ACTIVE)

    doctor = relationship("User", back_populates="sessions", lazy="selectin")
    messages = relationship("Message", back_populates="session", lazy="selectin", cascade="all, delete-orphan")
    report = relationship("Report", back_populates="session", uselist=False, lazy="selectin", cascade="all, delete-orphan")
