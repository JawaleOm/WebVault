"""Admin schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class AdminUserResponse(BaseModel):
    id: UUID
    email: str
    username: str
    full_name: str | None = None
    role: str
    is_active: bool
    plan: str
    crawl_quota: int
    crawls_used: int
    created_at: datetime
    last_login: datetime | None = None

    class Config:
        from_attributes = True


class AdminUserUpdate(BaseModel):
    role: str | None = None
    is_active: bool | None = None
    plan: str | None = None
    crawl_quota: int | None = None


class AdminStatsResponse(BaseModel):
    total_users: int = 0
    active_users: int = 0
    total_crawls: int = 0
    running_crawls: int = 0
    completed_crawls: int = 0
    failed_crawls: int = 0
    total_pages: int = 0
    total_storage_bytes: int = 0


class AdminLogResponse(BaseModel):
    id: int
    user_id: UUID | None = None
    crawl_id: UUID | None = None
    level: str
    message: str
    module: str | None = None
    extra: dict = {}
    created_at: datetime

    class Config:
        from_attributes = True
