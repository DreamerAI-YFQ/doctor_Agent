from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db_session
from app.models.user import User
from app.models.report import Report
from app.models.hitl_feedback import HITLFeedback
from app.schemas.hitl_feedback import HITLFeedbackCreate, HITLFeedbackUpdate, HITLFeedbackResponse
from app.core.security import get_current_user

router = APIRouter(prefix="/hitl", tags=["hitl"])


@router.post("", response_model=HITLFeedbackResponse, status_code=status.HTTP_201_CREATED)
async def create_feedback(
    feedback_data: HITLFeedbackCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    report_result = await db.execute(
        select(Report).where(Report.id == feedback_data.report_id)
    )
    report = report_result.scalar_one_or_none()

    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")

    feedback = HITLFeedback(
        report_id=feedback_data.report_id,
        feedback_type=feedback_data.feedback_type,
        target=feedback_data.target,
        original=feedback_data.original,
        corrected=feedback_data.corrected,
    )
    db.add(feedback)
    await db.flush()
    await db.refresh(feedback)
    return feedback


@router.get("/report/{report_id}", response_model=HITLFeedbackResponse)
async def get_feedback_by_report(
    report_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(HITLFeedback).where(HITLFeedback.report_id == report_id)
    )
    feedback = result.scalar_one_or_none()

    if not feedback:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feedback not found")

    return feedback


@router.patch("/{feedback_id}", response_model=HITLFeedbackResponse)
async def update_feedback(
    feedback_id: int,
    update_data: HITLFeedbackUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(HITLFeedback).where(HITLFeedback.id == feedback_id)
    )
    feedback = result.scalar_one_or_none()

    if not feedback:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feedback not found")

    if update_data.feedback_type is not None:
        feedback.feedback_type = update_data.feedback_type
    if update_data.target is not None:
        feedback.target = update_data.target
    if update_data.original is not None:
        feedback.original = update_data.original
    if update_data.corrected is not None:
        feedback.corrected = update_data.corrected

    await db.flush()
    await db.refresh(feedback)
    return feedback
