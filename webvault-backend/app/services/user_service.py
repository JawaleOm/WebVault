"""User service."""

from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.contact import Contact
from app.models.crawl import Crawl
from app.models.image import Image
from app.models.keyword import Keyword
from app.models.page import Page
from app.models.pdf_file import PdfFile
from app.models.user import User
from app.schemas.user import UserProfileUpdate, UserStatsResponse


class UserService:
    """Service to handle user profile updates and compile dashboard stats."""

    @staticmethod
    async def update_profile(
        db: AsyncSession, user_id: UUID, request: UserProfileUpdate
    ) -> User:
        res = await db.execute(select(User).where(User.id == user_id))
        user = res.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if request.full_name is not None:
            user.full_name = request.full_name
        if request.avatar_url is not None:
            user.avatar_url = request.avatar_url

        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def get_stats(db: AsyncSession, user_id: UUID) -> UserStatsResponse:
        """Compile aggregate stats for a user's account dashboard."""
        # Total crawls
        crawls_res = await db.execute(
            select(func.count(Crawl.id)).where(Crawl.user_id == user_id)
        )
        total_crawls = crawls_res.scalar() or 0

        # Total pages
        pages_res = await db.execute(
            select(func.count(Page.id)).where(Page.user_id == user_id)
        )
        total_pages = pages_res.scalar() or 0

        # Total images
        imgs_res = await db.execute(
            select(func.count(Image.id)).where(Image.user_id == user_id)
        )
        total_images = imgs_res.scalar() or 0

        # Total PDFs
        pdfs_res = await db.execute(
            select(func.count(PdfFile.id)).where(PdfFile.user_id == user_id)
        )
        total_pdfs = pdfs_res.scalar() or 0

        # Total contacts
        contacts_res = await db.execute(
            select(func.count(Contact.id)).where(Contact.user_id == user_id)
        )
        total_contacts = contacts_res.scalar() or 0

        # Total keywords
        kws_res = await db.execute(
            select(func.count(Keyword.id)).where(Keyword.user_id == user_id)
        )
        total_keywords = kws_res.scalar() or 0

        # User quota info
        user_res = await db.execute(select(User).where(User.id == user_id))
        user = user_res.scalar_one_or_none()
        crawls_used = user.crawls_used if user else 0
        quota = user.crawl_quota if user else 10

        return UserStatsResponse(
            total_crawls=total_crawls,
            total_pages=total_pages,
            total_images=total_images,
            total_pdfs=total_pdfs,
            total_contacts=total_contacts,
            total_keywords=total_keywords,
            crawls_this_month=crawls_used,
            quota_remaining=max(0, quota - crawls_used),
        )
