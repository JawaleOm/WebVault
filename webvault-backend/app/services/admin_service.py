"""Admin service."""

from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.crawl import Crawl
from app.models.log import Log
from app.models.page import Page
from app.models.user import User
from app.schemas.admin import AdminLogResponse, AdminStatsResponse, AdminUserUpdate


class AdminService:
    """Service to handle administrative operations, platform stats, and system logs."""

    @staticmethod
    async def list_users(db: AsyncSession, page: int = 1, page_size: int = 20):
        offset = (page - 1) * page_size
        total_res = await db.execute(select(func.count(User.id)))
        total = total_res.scalar() or 0

        res = await db.execute(
            select(User)
            .order_by(User.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        return list(res.scalars().all()), total

    @staticmethod
    async def update_user(
        db: AsyncSession, target_user_id: UUID, request: AdminUserUpdate
    ) -> User:
        res = await db.execute(select(User).where(User.id == target_user_id))
        user = res.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if request.role is not None:
            user.role = request.role
        if request.is_active is not None:
            user.is_active = request.is_active
        if request.plan is not None:
            user.plan = request.plan
        if request.crawl_quota is not None:
            user.crawl_quota = request.crawl_quota

        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def get_system_stats(db: AsyncSession) -> AdminStatsResponse:
        """Compile platform-wide stats."""
        users_count_res = await db.execute(select(func.count(User.id)))
        total_users = users_count_res.scalar() or 0

        active_users_res = await db.execute(
            select(func.count(User.id)).where(User.is_active == True)
        )
        active_users = active_users_res.scalar() or 0

        crawls_res = await db.execute(select(func.count(Crawl.id)))
        total_crawls = crawls_res.scalar() or 0

        running_res = await db.execute(
            select(func.count(Crawl.id)).where(Crawl.status == "running")
        )
        running_crawls = running_res.scalar() or 0

        completed_res = await db.execute(
            select(func.count(Crawl.id)).where(Crawl.status == "completed")
        )
        completed_crawls = completed_res.scalar() or 0

        failed_res = await db.execute(
            select(func.count(Crawl.id)).where(Crawl.status == "failed")
        )
        failed_crawls = failed_res.scalar() or 0

        pages_res = await db.execute(select(func.count(Page.id)))
        total_pages = pages_res.scalar() or 0

        import os

        from app.config import settings

        def get_dir_size(path: str) -> int:
            total = 0
            if not os.path.exists(path):
                return 0
            try:
                for entry in os.scandir(path):
                    if entry.is_file():
                        total += entry.stat().st_size
                    elif entry.is_dir():
                        total += get_dir_size(entry.path)
            except Exception:
                pass
            return total

        uploads_size = get_dir_size(settings.upload_dir)
        exports_size = get_dir_size(settings.export_dir)
        total_storage_bytes = uploads_size + exports_size

        return AdminStatsResponse(
            total_users=total_users,
            active_users=active_users,
            total_crawls=total_crawls,
            running_crawls=running_crawls,
            completed_crawls=completed_crawls,
            failed_crawls=failed_crawls,
            total_pages=total_pages,
            total_storage_bytes=total_storage_bytes,
        )

    @staticmethod
    async def list_logs(db: AsyncSession, page: int = 1, page_size: int = 50):
        offset = (page - 1) * page_size
        total_res = await db.execute(select(func.count(Log.id)))
        total = total_res.scalar() or 0

        res = await db.execute(
            select(Log).order_by(desc(Log.created_at)).offset(offset).limit(page_size)
        )
        return list(res.scalars().all()), total


class SyncAdminService(AdminService):
    pass
