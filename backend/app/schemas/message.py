from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


class MessageBase(BaseModel):
    role: str = Field(..., description="user or agent")
    agent_name: Optional[str] = None
    content: Optional[str] = None


class MessageCreate(MessageBase):
    session_id: int


class MessageResponse(MessageBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    media_keys: List[str] = []
    created_at: datetime
    updated_at: datetime
