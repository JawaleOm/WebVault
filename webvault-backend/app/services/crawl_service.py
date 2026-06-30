"""Crawl service."""

from datetime import datetime, timezone
from uuid import UUID

from fastapi import BackgroundTasks, HTTPException, status
from loguru import logger
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.cache.redis_client import redis_client
from app.models.contact import Contact
from app.models.crawl import Crawl
from app.models.image import Image
from app.models.keyword import Keyword
from app.models.link import Link
from app.models.page import Page
from app.models.pdf_file import PdfFile
from app.models.tables_data import TableData
from app.schemas.crawl import CrawlCreateRequest, CrawlListResponse, CrawlResponse
from app.tasks.crawl_tasks import start_crawl


class CrawlService:
    """Service to manage crawls, submit crawl tasks, and query extracted crawl data."""

    @staticmethod
    async def create_crawl(
        db: AsyncSession, user_id: UUID, request: CrawlCreateRequest
    ) -> Crawl:
        """Create and queue a crawl job."""
        # Check quota
        from app.models.user import User

        user_res = await db.execute(select(User).where(User.id == user_id))
        user = user_res.scalar_one_or_none()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if user.crawls_used >= user.crawl_quota and user.role != "admin":
            raise HTTPException(status_code=429, detail="Monthly crawl quota exceeded")

        new_crawl = Crawl(
            user_id=user_id,
            project_id=request.project_id,
            url=request.url,
            status="queued",
            crawl_depth=request.crawl_depth,
            max_pages=request.max_pages,
            respect_robots=request.respect_robots,
            follow_external_links=request.follow_external_links,
            include_pdfs=request.include_pdfs,
            include_images=request.include_images,
        )
        db.add(new_crawl)
        user.crawls_used += 1
        await db.commit()
        await db.refresh(new_crawl)

        # Trigger background worker task
        config = {
            "crawl_depth": request.crawl_depth,
            "max_pages": request.max_pages,
            "respect_robots": request.respect_robots,
            "follow_external_links": request.follow_external_links,
            "include_pdfs": request.include_pdfs,
            "include_images": request.include_images,
            "user_agent": "WebVaultBot/1.0",
            "crawl_delay": 1.0,
        }

        from celery_app import celery

        if celery.conf.task_always_eager:
            import asyncio
            import uuid

            task_id = str(uuid.uuid4())
            new_crawl.celery_task_id = task_id
            await db.commit()

            def run_delayed():
                import time

                time.sleep(0.2)
                start_crawl.delay(str(new_crawl.id), request.url, config)

            asyncio.create_task(asyncio.to_thread(run_delayed))
        else:
            task = start_crawl.delay(str(new_crawl.id), request.url, config)
            new_crawl.celery_task_id = task.id
            await db.commit()

        logger.info(f"Queued crawl task {new_crawl.id} for URL {request.url}")
        return new_crawl

    @staticmethod
    async def get_crawl(db: AsyncSession, crawl_id: UUID, user_id: UUID) -> Crawl:
        res = await db.execute(
            select(Crawl).where(Crawl.id == crawl_id, Crawl.user_id == user_id)
        )
        crawl = res.scalar_one_or_none()
        if not crawl:
            raise HTTPException(status_code=404, detail="Crawl job not found")
        return crawl

    @staticmethod
    async def list_crawls(
        db: AsyncSession, user_id: UUID, page: int = 1, page_size: int = 10
    ) -> CrawlListResponse:
        offset = (page - 1) * page_size
        total_res = await db.execute(
            select(func.count(Crawl.id)).where(Crawl.user_id == user_id)
        )
        total = total_res.scalar() or 0

        res = await db.execute(
            select(Crawl)
            .where(Crawl.user_id == user_id)
            .order_by(desc(Crawl.created_at))
            .offset(offset)
            .limit(page_size)
        )
        crawls = list(res.scalars().all())

        return CrawlListResponse(
            crawls=crawls, total=total, page=page, page_size=page_size
        )

    @staticmethod
    async def get_live_status(crawl_id: UUID) -> dict:
        """Get live crawl statistics cached in Redis."""
        key = f"webvault:crawl:progress:{crawl_id}"
        progress = await redis_client.get_json(key)
        if not progress:
            return {"crawl_id": crawl_id, "status": "unknown"}
        return progress

    @staticmethod
    async def cancel_crawl(db: AsyncSession, crawl_id: UUID, user_id: UUID):
        """Cancel a running crawl task."""
        crawl = await CrawlService.get_crawl(db, crawl_id, user_id)
        if crawl.status in ("completed", "failed", "cancelled"):
            raise HTTPException(status_code=400, detail="Crawl job has already ended")

        if crawl.celery_task_id:
            from celery_app import celery

            celery.control.revoke(crawl.celery_task_id, terminate=True)

        crawl.status = "cancelled"
        crawl.completed_at = datetime.now(timezone.utc)
        await db.commit()

        # Update Redis status
        key = f"webvault:crawl:progress:{crawl_id}"
        prog = await redis_client.get_json(key)
        if prog:
            prog["status"] = "cancelled"
            await redis_client.set_json(key, prog)

    @staticmethod
    async def restart_crawl(db: AsyncSession, crawl_id: UUID, user_id: UUID) -> Crawl:
        """Restart an existing crawl job by spawning a new one with the same configuration."""
        old_crawl = await CrawlService.get_crawl(db, crawl_id, user_id)

        # Create a new crawl request based on the old crawl's settings
        request = CrawlCreateRequest(
            project_id=old_crawl.project_id,
            url=old_crawl.url,
            crawl_depth=old_crawl.crawl_depth,
            max_pages=old_crawl.max_pages,
            respect_robots=old_crawl.respect_robots,
            follow_external_links=old_crawl.follow_external_links,
            include_pdfs=old_crawl.include_pdfs,
            include_images=old_crawl.include_images,
        )
        return await CrawlService.create_crawl(db, user_id, request)

    @staticmethod
    async def delete_crawl(db: AsyncSession, crawl_id: UUID, user_id: UUID):
        """Delete crawl and all cascaded data."""
        crawl = await CrawlService.get_crawl(db, crawl_id, user_id)
        await db.delete(crawl)
        await db.commit()

        # Clean search index in Meilisearch
        from app.search.meilisearch_client import meili_client

        index_uid = f"crawl_{str(crawl_id).replace('-', '_')}"
        meili_client.delete_index(index_uid)

        # Clear Redis keys
        for suffix in ["queue", "visited", "progress"]:
            await redis_client.delete(f"webvault:crawl:{suffix}:{crawl_id}")

    @staticmethod
    async def get_pages(
        db: AsyncSession,
        crawl_id: UUID,
        user_id: UUID,
        page: int = 1,
        page_size: int = 20,
    ):
        offset = (page - 1) * page_size
        total_res = await db.execute(
            select(func.count(Page.id)).where(
                Page.crawl_id == crawl_id, Page.user_id == user_id
            )
        )
        total = total_res.scalar() or 0

        res = await db.execute(
            select(Page)
            .where(Page.crawl_id == crawl_id, Page.user_id == user_id)
            .offset(offset)
            .limit(page_size)
        )
        return list(res.scalars().all()), total

    @staticmethod
    async def get_images(db: AsyncSession, crawl_id: UUID, user_id: UUID):
        res = await db.execute(
            select(Image).where(Image.crawl_id == crawl_id, Image.user_id == user_id)
        )
        return list(res.scalars().all())

    @staticmethod
    async def get_pdfs(db: AsyncSession, crawl_id: UUID, user_id: UUID):
        res = await db.execute(
            select(PdfFile).where(
                PdfFile.crawl_id == crawl_id, PdfFile.user_id == user_id
            )
        )
        return list(res.scalars().all())

    @staticmethod
    async def get_contacts(db: AsyncSession, crawl_id: UUID, user_id: UUID):
        res = await db.execute(
            select(Contact).where(
                Contact.crawl_id == crawl_id, Contact.user_id == user_id
            )
        )
        return list(res.scalars().all())

    @staticmethod
    async def get_links(db: AsyncSession, crawl_id: UUID, user_id: UUID):
        res = await db.execute(
            select(Link).where(Link.crawl_id == crawl_id, Link.user_id == user_id)
        )
        return list(res.scalars().all())

    @staticmethod
    async def get_keywords(db: AsyncSession, crawl_id: UUID, user_id: UUID):
        res = await db.execute(
            select(Keyword).where(
                Keyword.crawl_id == crawl_id, Keyword.user_id == user_id
            )
        )
        return list(res.scalars().all())

    @staticmethod
    async def get_tables(db: AsyncSession, crawl_id: UUID, user_id: UUID):
        res = await db.execute(
            select(TableData).where(
                TableData.crawl_id == crawl_id, TableData.user_id == user_id
            )
        )
        return list(res.scalars().all())
