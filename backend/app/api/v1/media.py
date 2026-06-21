from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db_session
from app.models.user import User
from app.schemas.media import MediaUploadResponse, AudioTranscribeResponse
from app.core.security import get_current_user
from app.services.media_service import MediaService
from app.services.asr_service import ASRService

router = APIRouter(prefix="/media", tags=["media"])


@router.post("/image", response_model=MediaUploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an image",
        )

    media_service = MediaService()
    result = await media_service.upload_image(file, current_user.id)

    return result


@router.post("/audio", response_model=MediaUploadResponse)
async def upload_audio(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    if not file.content_type or not file.content_type.startswith("audio/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be an audio",
        )

    media_service = MediaService()
    result = await media_service.upload_audio(file, current_user.id)

    return result


@router.post("/audio/transcribe", response_model=AudioTranscribeResponse)
async def transcribe_audio(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    asr_service = ASRService()
    audio_bytes = await file.read()

    result = await asr_service.transcribe(audio_bytes)

    return result
