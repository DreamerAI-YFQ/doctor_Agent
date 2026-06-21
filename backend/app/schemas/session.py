from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum


class SessionStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class SessionBase(BaseModel):
    patient_name: Optional[str] = Field(None, max_length=100)


class SessionCreate(SessionBase):
    pass


class SessionUpdate(BaseModel):
    status: Optional[SessionStatus] = None
    patient_name: Optional[str] = None


class SessionResponse(SessionBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    doctor_id: int
    status: SessionStatus
    created_at: datetime
    updated_at: datetime


class SessionWithMessages(SessionResponse):
    messages: List["MessageResponse"] = []
