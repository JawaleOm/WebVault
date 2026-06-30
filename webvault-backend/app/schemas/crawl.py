"""Crawl schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class CrawlCreateRequest(BaseModel):
    url: str = Field(..., min_length=10)
    crawl_depth: int = Field(3, ge=1, le=10)
    max_pages: int = Field(500, ge=1, le=10000)
    respect_robots: bool = True
    follow_external_links: bool = False
    include_pdfs: bool = True
    include_images: bool = True
    project_id: UUID | None = None


class CrawlResponse(BaseModel):
    id: UUID
    user_id: UUID
    url: str
    status: str
    crawl_depth: int
    max_pages: int
    respect_robots: bool
    follow_external_links: bool
    include_pdfs: bool
    include_images: bool
    pages_discovered: int = 0
    pages_crawled: int = 0
    pages_failed: int = 0
    images_extracted: int = 0
    pdfs_extracted: int = 0
    emails_extracted: int = 0
    phones_extracted: int = 0
    tables_extracted: int = 0
    keywords_extracted: int = 0
    crawl_speed_pages_per_min: float = 0
    queue_size: int = 0
    error_count: int = 0
    started_at: datetime | None = None
    completed_at: datetime | None = None
    duration_seconds: int | None = None
    celery_task_id: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CrawlStatusResponse(BaseModel):
    crawl_id: UUID
    status: str
    url: str
    pages_discovered: int = 0
    pages_crawled: int = 0
    pages_failed: int = 0
    queue_size: int = 0
    crawl_speed: float = 0
    images_extracted: int = 0
    pdfs_extracted: int = 0
    emails_found: int = 0
    phones_found: int = 0
    current_url: str | None = None
    started_at: datetime | None = None
    elapsed_seconds: int = 0
    error_count: int = 0
    recent_errors: list[dict] = []


class CrawlCreateResponse(BaseModel):
    crawl_id: UUID
    status: str
    celery_task_id: str | None = None
    message: str


class CrawlListResponse(BaseModel):
    crawls: list[CrawlResponse]
    total: int
    page: int
    page_size: int
