"""User schemas."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    email: str
    username: str
    full_name: str | None = None


class UserResponse(UserBase):
    id: UUID
    avatar_url: str | None = None
    role: str = "user"
    is_active: bool = True
    is_verified: bool = False
    plan: str = "free"
    crawl_quota: int = 10
    crawls_used: int = 0
    created_at: datetime
    last_login: datetime | None = None

    class Config:
        from_attributes = True


class UserProfileUpdate(BaseModel):
    full_name: str | None = None
    avatar_url: str | None = None


class UserStatsResponse(BaseModel):
    total_crawls: int = 0
    total_pages: int = 0
    total_images: int = 0
    total_pdfs: int = 0
    total_contacts: int = 0
    total_keywords: int = 0
    crawls_this_month: int = 0
    quota_remaining: int = 0
