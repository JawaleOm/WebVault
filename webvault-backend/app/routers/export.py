"""Export router."""

import os
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.services.export_service import ExportService
from app.storage.file_manager import file_manager

router = APIRouter()


@router.post("/{crawl_id}/csv")
async def export_csv(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate a CSV export of crawl pages."""
    filename = await ExportService.export_csv(db, crawl_id, current_user.id)
    return {"filename": filename, "download_url": f"/api/v1/export/download/{filename}"}


@router.post("/{crawl_id}/excel")
async def export_excel(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate an Excel export containing multiple data tabs (pages, images, contacts)."""
    filename = await ExportService.export_excel(db, crawl_id, current_user.id)
    return {"filename": filename, "download_url": f"/api/v1/export/download/{filename}"}


@router.post("/{crawl_id}/pdf")
async def export_pdf(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate a styled PDF summary report."""
    filename = await ExportService.export_pdf(db, crawl_id, current_user.id)
    return {"filename": filename, "download_url": f"/api/v1/export/download/{filename}"}


@router.get("/download/{filename}")
async def download_file(filename: str, current_user: User = Depends(get_current_user)):
    """Download an export file by filename."""
    filepath = file_manager.get_export_path(filename)
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="File not found or has expired")
    return FileResponse(
        path=str(filepath), filename=filename, media_type="application/octet-stream"
    )
