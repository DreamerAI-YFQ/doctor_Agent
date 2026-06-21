from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Any
from datetime import datetime


class ReportBase(BaseModel):
    western: Optional[dict] = None
    tcm: Optional[dict] = None
    prescription: Optional[dict] = None
    red_flags: Optional[List[Any]] = Field(default_factory=list)


class ReportCreate(ReportBase):
    session_id: int


class ReportUpdate(BaseModel):
    western: Optional[dict] = None
    tcm: Optional[dict] = None
    prescription: Optional[dict] = None
    red_flags: Optional[List[Any]] = None


class ReportResponse(ReportBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    session_id: int
    created_at: datetime
    updated_at: datetime
