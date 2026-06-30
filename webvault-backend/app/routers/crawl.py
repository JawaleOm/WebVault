"""Crawl router."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.crawl import (
    CrawlCreateRequest,
    CrawlCreateResponse,
    CrawlListResponse,
    CrawlResponse,
    CrawlStatusResponse,
)
from app.schemas.page import (
    ContactResponse,
    ImageResponse,
    KeywordResponse,
    LinkResponse,
    PageListResponse,
    PageResponse,
    PdfResponse,
    TableDataResponse,
)
from app.services.crawl_service import CrawlService

router = APIRouter()


@router.post(
    "", response_model=CrawlCreateResponse, status_code=status.HTTP_202_ACCEPTED
)
async def create_crawl(
    request: CrawlCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Start a new crawl job."""
    crawl = await CrawlService.create_crawl(db, current_user.id, request)
    return CrawlCreateResponse(
        crawl_id=crawl.id,
        status=crawl.status,
        celery_task_id=crawl.celery_task_id,
        message="Crawl job queued successfully",
    )


@router.post(
    "/start", response_model=CrawlCreateResponse, status_code=status.HTTP_202_ACCEPTED
)
async def start_crawl_alias(
    request: CrawlCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Start a new crawl job (alias for /crawl)."""
    return await create_crawl(request, current_user, db)


@router.get("", response_model=CrawlListResponse)
async def list_crawls(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all crawls for current user."""
    return await CrawlService.list_crawls(db, current_user.id, page, page_size)


@router.get("/{crawl_id}", response_model=CrawlResponse)
async def get_crawl(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get details of a crawl job."""
    return await CrawlService.get_crawl(db, crawl_id, current_user.id)


@router.get("/{crawl_id}/status")
async def get_crawl_status(
    crawl_id: UUID, current_user: User = Depends(get_current_user)
):
    """Get live status of crawl (polling/Websocket helper)."""
    return await CrawlService.get_live_status(crawl_id)


@router.post("/{crawl_id}/cancel", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_crawl(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancel a running crawl job."""
    await CrawlService.cancel_crawl(db, crawl_id, current_user.id)


@router.post("/{crawl_id}/stop", status_code=status.HTTP_204_NO_CONTENT)
async def stop_crawl_alias(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Stop a running crawl job (alias for /cancel)."""
    await cancel_crawl(crawl_id, current_user, db)


@router.post(
    "/{crawl_id}/restart",
    response_model=CrawlCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def restart_crawl(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Restart a crawl job by spawning a new one with the same configuration."""
    crawl = await CrawlService.restart_crawl(db, crawl_id, current_user.id)
    return CrawlCreateResponse(
        crawl_id=crawl.id,
        status=crawl.status,
        celery_task_id=crawl.celery_task_id,
        message="Crawl job restarted successfully",
    )


@router.delete("/{crawl_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_crawl(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a crawl job and all associated extracted data."""
    await CrawlService.delete_crawl(db, crawl_id, current_user.id)


@router.get("/{crawl_id}/pages", response_model=PageListResponse)
async def get_crawl_pages(
    crawl_id: UUID,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get paginated page data extracted during the crawl."""
    pages, total = await CrawlService.get_pages(
        db, crawl_id, current_user.id, page, page_size
    )
    return PageListResponse(pages=pages, total=total, page=page, page_size=page_size)


@router.get("/{crawl_id}/images", response_model=List[ImageResponse])
async def get_crawl_images(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all image metadata extracted during the crawl."""
    return await CrawlService.get_images(db, crawl_id, current_user.id)


@router.get("/{crawl_id}/pdfs", response_model=List[PdfResponse])
async def get_crawl_pdfs(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all PDF metadata extracted during the crawl."""
    return await CrawlService.get_pdfs(db, crawl_id, current_user.id)


@router.get("/{crawl_id}/contacts", response_model=List[ContactResponse])
async def get_crawl_contacts(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all emails and phone numbers extracted during the crawl."""
    return await CrawlService.get_contacts(db, crawl_id, current_user.id)


@router.get("/{crawl_id}/links", response_model=List[LinkResponse])
async def get_crawl_links(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all hyperlinks extracted during the crawl."""
    return await CrawlService.get_links(db, crawl_id, current_user.id)


@router.get("/{crawl_id}/keywords", response_model=List[KeywordResponse])
async def get_crawl_keywords(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all keywords extracted during the crawl."""
    return await CrawlService.get_keywords(db, crawl_id, current_user.id)


@router.get("/{crawl_id}/tables", response_model=List[TableDataResponse])
async def get_crawl_tables(
    crawl_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get all table structures extracted during the crawl."""
    return await CrawlService.get_tables(db, crawl_id, current_user.id)
