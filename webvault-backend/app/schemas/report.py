"""Report schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class ReportResponse(BaseModel):
    id: UUID
    crawl_id: UUID
    title: str
    summary: str | None = None
    stats: dict = {}
    categories: dict = {}
    top_keywords: list = []
    contact_summary: dict = {}
    error_summary: dict = {}
    ai_insights: str | None = None
    is_public: bool = False
    share_token: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReportListResponse(BaseModel):
    reports: list[ReportResponse]
    total: int
