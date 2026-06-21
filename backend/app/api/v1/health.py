from fastapi import APIRouter

from app.schemas.health import HealthResponse
from app.config import settings

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="ok", version=settings.VERSION)


@router.get("/ping")
async def ping():
    return {"message": "pong"}
