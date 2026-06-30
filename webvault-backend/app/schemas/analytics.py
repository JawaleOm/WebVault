"""Analytics schemas."""

from pydantic import BaseModel


class ContentDistributionItem(BaseModel):
    type: str
    count: int
    percentage: float


class CategoryDistributionItem(BaseModel):
    category: str
    count: int
    percentage: float


class TimelinePoint(BaseModel):
    timestamp: str
    pages_crawled: int


class KeywordItem(BaseModel):
    keyword: str
    frequency: int
    score: float


class AnalyticsSummary(BaseModel):
    total_pages: int = 0
    total_images: int = 0
    total_pdfs: int = 0
    total_tables: int = 0
    total_emails: int = 0
    total_phones: int = 0
    total_links: int = 0
    internal_links: int = 0
    external_links: int = 0
    unique_keywords: int = 0
    total_word_count: int = 0
    avg_words_per_page: float = 0
    duplicate_pages: int = 0
    crawl_duration_seconds: int = 0
    avg_page_load_ms: float = 0


class AnalyticsResponse(BaseModel):
    crawl_id: str
    url: str
    summary: AnalyticsSummary
    content_distribution: list[ContentDistributionItem] = []
    category_distribution: list[CategoryDistributionItem] = []
    top_keywords: list[KeywordItem] = []
    crawl_timeline: list[TimelinePoint] = []
