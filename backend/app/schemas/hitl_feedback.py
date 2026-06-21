from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Any, List
from datetime import datetime


class HITLFeedbackBase(BaseModel):
    feedback_type: str = Field(..., description="accept/reject/modify")
    target: str = Field(..., description="诊断项目target")
    original: Optional[Any] = None
    corrected: Optional[Any] = None


class HITLFeedbackCreate(HITLFeedbackBase):
    report_id: int


class HITLFeedbackUpdate(BaseModel):
    feedback_type: Optional[str] = None
    target: Optional[str] = None
    original: Optional[Any] = None
    corrected: Optional[Any] = None


class HITLFeedbackResponse(HITLFeedbackBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int
    created_at: datetime
    updated_at: datetime
