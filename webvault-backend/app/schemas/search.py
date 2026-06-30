"""Search schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    crawl_id: UUID | None = None
    filters: dict = Field(default_factory=dict)
    page_number: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)


class SearchResultItem(BaseModel):
    id: UUID
    type: str  # page, pdf, image
    url: str
    title: str | None = None
    snippet: str | None = None
    highlights: dict = {}
    ai_category: str | None = None
    ai_tags: list[str] = []
    score: float = 0.0
    crawled_at: datetime | None = None


class SearchResponse(BaseModel):
    query: str
    total_hits: int = 0
    processing_time_ms: float = 0
    results: list[SearchResultItem] = []
    facets: dict = {}


class SearchHistoryItem(BaseModel):
    id: UUID
    query: str
    result_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True
