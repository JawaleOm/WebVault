"""Analytics service."""

from uuid import UUID

from fastapi import HTTPException
from loguru import logger
from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.cache.cache_manager import cache_manager
from app.models.contact import Contact
from app.models.crawl import Crawl
from app.models.image import Image
from app.models.keyword import Keyword
from app.models.link import Link
from app.models.page import Page
from app.models.pdf_file import PdfFile
from app.models.tables_data import TableData
from app.schemas.analytics import (
    AnalyticsResponse,
    AnalyticsSummary,
    CategoryDistributionItem,
    ContentDistributionItem,
    KeywordItem,
    TimelinePoint,
)


class AnalyticsService:
    """Service to aggregate metrics for crawls and populate dashboard charts."""

    @staticmethod
    async def get_analytics(
        db: AsyncSession, crawl_id: UUID, user_id: UUID
    ) -> AnalyticsResponse:
        """Fetch and aggregate crawl analytics, with Redis caching support."""
        # Try Cache first
        cached = await cache_manager.get_analytics(str(crawl_id))
        if cached:
            return AnalyticsResponse(**cached)

        # Retrieve Crawl record
        crawl_res = await db.execute(
            select(Crawl).where(Crawl.id == crawl_id, Crawl.user_id == user_id)
        )
        crawl = crawl_res.scalar_one_or_none()
        if not crawl:
            raise HTTPException(status_code=404, detail="Crawl job not found")

        # 1. Total Counts
        pages_count_res = await db.execute(
            select(func.count(Page.id)).where(Page.crawl_id == crawl_id)
        )
        total_pages = pages_count_res.scalar() or 0

        images_count_res = await db.execute(
            select(func.count(Image.id)).where(Image.crawl_id == crawl_id)
        )
        total_images = images_count_res.scalar() or 0

        pdfs_count_res = await db.execute(
            select(func.count(PdfFile.id)).where(PdfFile.crawl_id == crawl_id)
        )
        total_pdfs = pdfs_count_res.scalar() or 0

        tables_count_res = await db.execute(
            select(func.count(TableData.id)).where(TableData.crawl_id == crawl_id)
        )
        total_tables = tables_count_res.scalar() or 0

        contacts_res = await db.execute(
            select(Contact.contact_type, func.count(Contact.id))
            .where(Contact.crawl_id == crawl_id)
            .group_by(Contact.contact_type)
        )
        contacts_counts = dict(contacts_res.all())
        total_emails = contacts_counts.get("email", 0)
        total_phones = contacts_counts.get("phone", 0)

        links_res = await db.execute(
            select(Link.is_internal, func.count(Link.id))
            .where(Link.crawl_id == crawl_id)
            .group_by(Link.is_internal)
        )
        links_counts = dict(links_res.all())
        internal_links = links_counts.get(True, 0)
        external_links = links_counts.get(False, 0)
        total_links = internal_links + external_links

        # Word count stats
        words_res = await db.execute(
            select(func.sum(Page.word_count), func.avg(Page.word_count)).where(
                Page.crawl_id == crawl_id
            )
        )
        total_word_count, avg_words_per_page = words_res.all()[0]
        total_word_count = total_word_count or 0
        avg_words_per_page = float(avg_words_per_page or 0.0)

        # Duplicate count
        dup_res = await db.execute(
            select(func.count(Page.id)).where(
                Page.crawl_id == crawl_id, Page.is_duplicate == True
            )
        )
        duplicate_pages = dup_res.scalar() or 0

        # Page load time average
        load_res = await db.execute(
            select(func.avg(Page.load_time_ms)).where(Page.crawl_id == crawl_id)
        )
        avg_page_load_ms = float(load_res.scalar() or 0.0)

        # Assemble summary
        summary = AnalyticsSummary(
            total_pages=total_pages,
            total_images=total_images,
            total_pdfs=total_pdfs,
            total_tables=total_tables,
            total_emails=total_emails,
            total_phones=total_phones,
            total_links=total_links,
            internal_links=internal_links,
            external_links=external_links,
            total_word_count=total_word_count,
            avg_words_per_page=round(avg_words_per_page, 2),
            duplicate_pages=duplicate_pages,
            crawl_duration_seconds=crawl.duration_seconds or 0,
            avg_page_load_ms=round(avg_page_load_ms, 2),
        )

        # 2. Content Distribution
        content_items = [
            {"type": "page", "count": total_pages},
            {"type": "image", "count": total_images},
            {"type": "pdf", "count": total_pdfs},
            {"type": "table", "count": total_tables},
            {"type": "email", "count": total_emails},
            {"type": "phone", "count": total_phones},
        ]
        grand_total = sum(x["count"] for x in content_items)
        content_distribution = [
            ContentDistributionItem(
                type=x["type"],
                count=x["count"],
                percentage=(
                    round((x["count"] / grand_total * 100), 2) if grand_total > 0 else 0
                ),
            )
            for x in content_items
        ]

        # 3. Category Breakdown
        cat_res = await db.execute(
            select(Page.ai_category, func.count(Page.id))
            .where(Page.crawl_id == crawl_id)
            .group_by(Page.ai_category)
        )
        cat_data = cat_res.all()
        cat_total = sum(count for _, count in cat_data)
        category_distribution = [
            CategoryDistributionItem(
                category=cat or "other",
                count=count,
                percentage=round((count / cat_total * 100), 2) if cat_total > 0 else 0,
            )
            for cat, count in cat_data
        ]

        # 4. Top Keywords
        kw_res = await db.execute(
            select(Keyword)
            .where(Keyword.crawl_id == crawl_id)
            .order_by(Keyword.frequency.desc())
            .limit(10)
        )
        top_kws = kw_res.scalars().all()
        top_keywords = [
            KeywordItem(
                keyword=kw.keyword, frequency=kw.frequency, score=kw.score or 0.0
            )
            for kw in top_kws
        ]

        # 5. Timeline points
        timeline_res = await db.execute(
            select(func.date_trunc("minute", Page.crawled_at), func.count(Page.id))
            .where(Page.crawl_id == crawl_id, Page.crawled_at != None)
            .group_by(func.date_trunc("minute", Page.crawled_at))
            .order_by(func.date_trunc("minute", Page.crawled_at))
        )
        timeline_data = timeline_res.all()
        crawl_timeline = [
            TimelinePoint(timestamp=dt.isoformat(), pages_crawled=count)
            for dt, count in timeline_data
            if dt
        ]

        response = AnalyticsResponse(
            crawl_id=str(crawl_id),
            url=crawl.url,
            summary=summary,
            content_distribution=content_distribution,
            category_distribution=category_distribution,
            top_keywords=top_keywords,
            crawl_timeline=crawl_timeline,
        )

        # Cache analytics response in Redis
        await cache_manager.set_analytics(str(crawl_id), response.dict())

        return response
