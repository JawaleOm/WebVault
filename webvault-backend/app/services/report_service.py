"""Report service."""

import secrets
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import Report
from app.schemas.report import ReportListResponse, ReportResponse


class ReportService:
    """Service to query, share, and delete crawl summary reports."""

    @staticmethod
    async def get_report(db: AsyncSession, report_id: UUID, user_id: UUID) -> Report:
        res = await db.execute(
            select(Report).where(Report.id == report_id, Report.user_id == user_id)
        )
        report = res.scalar_one_or_none()
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        return report

    @staticmethod
    async def list_reports(
        db: AsyncSession, user_id: UUID, page: int = 1, page_size: int = 10
    ) -> ReportListResponse:
        offset = (page - 1) * page_size
        total_res = await db.execute(
            select(func.count(Report.id)).where(Report.user_id == user_id)
        )
        total = total_res.scalar() or 0

        res = await db.execute(
            select(Report)
            .where(Report.user_id == user_id)
            .order_by(Report.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        reports = list(res.scalars().all())
        return ReportListResponse(reports=reports, total=total)

    @staticmethod
    async def delete_report(db: AsyncSession, report_id: UUID, user_id: UUID):
        report = await ReportService.get_report(db, report_id, user_id)
        await db.delete(report)
        await db.commit()

    @staticmethod
    async def share_report(db: AsyncSession, report_id: UUID, user_id: UUID) -> str:
        """Create or return a public share token for a report."""
        report = await ReportService.get_report(db, report_id, user_id)
        if not report.share_token:
            report.share_token = secrets.token_urlsafe(16)
            report.is_public = True
            await db.commit()
            await db.refresh(report)
        return str(report.share_token)

    @staticmethod
    async def get_public_report(db: AsyncSession, share_token: str) -> Report:
        """Fetch report by public share token."""
        res = await db.execute(
            select(Report).where(
                Report.share_token == share_token, Report.is_public == True
            )
        )
        report = res.scalar_one_or_none()
        if not report:
            raise HTTPException(
                status_code=404, detail="Shared report not found or is no longer public"
            )
        return report
