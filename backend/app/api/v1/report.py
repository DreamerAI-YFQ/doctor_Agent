from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import get_db_session
from app.models.user import User
from app.models.session import Session
from app.models.report import Report
from app.schemas.report import ReportCreate, ReportUpdate, ReportResponse
from app.core.security import get_current_user

router = APIRouter(prefix="/report", tags=["report"])


@router.post("", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
async def create_report(
    report_data: ReportCreate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    session_result = await db.execute(
        select(Session).where(
            Session.id == report_data.session_id,
            Session.doctor_id == current_user.id,
        )
    )
    session = session_result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    report = Report(
        session_id=report_data.session_id,
        western=report_data.western,
        tcm=report_data.tcm,
        prescription=report_data.prescription,
        red_flags=report_data.red_flags or [],
    )
    db.add(report)
    await db.flush()
    await db.refresh(report)
    return report


@router.get("/session/{session_id}", response_model=ReportResponse)
async def get_report_by_session(
    session_id: int,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    session_result = await db.execute(
        select(Session).where(
            Session.id == session_id,
            Session.doctor_id == current_user.id,
        )
    )
    if not session_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")

    result = await db.execute(
        select(Report).where(Report.session_id == session_id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")

    return report


@router.patch("/{report_id}", response_model=ReportResponse)
async def update_report(
    report_id: int,
    update_data: ReportUpdate,
    db: AsyncSession = Depends(get_db_session),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Report)
        .join(Session)
        .where(Report.id == report_id, Session.doctor_id == current_user.id)
    )
    report = result.scalar_one_or_none()

    if not report:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found")

    if update_data.western is not None:
        report.western = update_data.western
    if update_data.tcm is not None:
        report.tcm = update_data.tcm
    if update_data.prescription is not None:
        report.prescription = update_data.prescription
    if update_data.red_flags is not None:
        report.red_flags = update_data.red_flags

    await db.flush()
    await db.refresh(report)
    return report
