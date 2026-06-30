"""Page schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class PageResponse(BaseModel):
    id: UUID
    crawl_id: UUID
    url: str
    title: str | None = None
    meta_description: str | None = None
    word_count: int = 0
    summary: str | None = None
    ai_category: str | None = None
    ai_tags: list[str] = []
    ai_keywords: list[str] = []
    status_code: int | None = None
    load_time_ms: int | None = None
    page_size_bytes: int | None = None
    depth: int = 0
    crawl_status: str = "pending"
    is_duplicate: bool = False
    crawled_at: datetime | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class PageDetailResponse(PageResponse):
    canonical_url: str | None = None
    meta_keywords: list[str] = []
    meta_author: str | None = None
    meta_og_title: str | None = None
    meta_og_description: str | None = None
    meta_og_image: str | None = None
    h1_tags: list[str] = []
    h2_tags: list[str] = []
    h3_tags: list[str] = []
    paragraph_count: int = 0
    full_text: str | None = None
    language: str | None = None
    content_type: str | None = None
    error_message: str | None = None


class PageListResponse(BaseModel):
    pages: list[PageResponse]
    total: int
    page: int
    page_size: int


class ImageResponse(BaseModel):
    id: UUID
    src_url: str
    alt_text: str | None = None
    title: str | None = None
    width: int | None = None
    height: int | None = None
    file_size_bytes: int | None = None
    mime_type: str | None = None
    ai_description: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class PdfResponse(BaseModel):
    id: UUID
    src_url: str
    file_name: str | None = None
    file_size_bytes: int | None = None
    page_count: int | None = None
    summary: str | None = None
    ai_keywords: list[str] = []
    ai_category: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class ContactResponse(BaseModel):
    id: UUID
    contact_type: str
    value: str
    context: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class LinkResponse(BaseModel):
    id: UUID
    href: str
    anchor_text: str | None = None
    is_internal: bool = True
    is_broken: bool = False
    status_code: int | None = None
    link_type: str | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class KeywordResponse(BaseModel):
    keyword: str
    frequency: int = 1
    score: float = 0.0
    source: str | None = None

    class Config:
        from_attributes = True


class TableDataResponse(BaseModel):
    id: UUID
    headers: list[str] = []
    table_data: dict | list | None = None
    row_count: int = 0
    col_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True
