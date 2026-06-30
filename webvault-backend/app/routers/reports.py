"""Reports router."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.report import ReportListResponse, ReportResponse
from app.services.report_service import ReportService

router = APIRouter()


@router.get("", response_model=ReportListResponse)
async def list_reports(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all crawl reports for the user."""
    return await ReportService.list_reports(db, current_user.id, page, page_size)


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Retrieve detailed report by ID."""
    return await ReportService.get_report(db, report_id, current_user.id)


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_report(
    report_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a report."""
    await ReportService.delete_report(db, report_id, current_user.id)


@router.post("/{report_id}/share")
async def share_report(
    report_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate or retrieve a public share link token for a report."""
    share_token = await ReportService.share_report(db, report_id, current_user.id)
    return {"share_token": share_token, "url": f"/shared/report/{share_token}"}


@router.get("/shared/{share_token}", response_model=ReportResponse)
async def get_shared_report(share_token: str, db: AsyncSession = Depends(get_db)):
    """Retrieve a report publicly via share token (no auth required)."""
    return await ReportService.get_public_report(db, share_token)
