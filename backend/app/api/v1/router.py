from fastapi import APIRouter

from app.api.v1 import auth, consultation, media, report, hitl, health

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(consultation.router)
api_router.include_router(media.router)
api_router.include_router(report.router)
api_router.include_router(hitl.router)
api_router.include_router(health.router)
