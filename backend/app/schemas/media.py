from pydantic import BaseModel, Field
from typing import Optional, List


class MediaUploadResponse(BaseModel):
    key: str
    url: str
    content_type: str


class AudioTranscribeResponse(BaseModel):
    raw_text: str
    confidence: float
    normalized_text: Optional[str] = None
    extracted_symptoms: List[str] = Field(default_factory=list)
