"""Indexing tasks – pushes data to Meilisearch and generates final crawl reports."""

import json
from datetime import datetime, timezone

from loguru import logger
from sqlalchemy import func

from app.database import SyncSessionLocal
from app.models.contact import Contact
from app.models.crawl import Crawl
from app.models.keyword import Keyword
from app.models.page import Page
from app.models.report import Report
from app.models.search_index import SearchIndex
from app.search.meilisearch_client import meili_client
from celery_app import celery


@celery.task(name="app.tasks.index_tasks.index_page")
def index_page(page_id: str, crawl_id: str):
    """Celery task to push page data to Meilisearch."""
    logger.info(f"Indexing page {page_id} in Meilisearch")
    db = SyncSessionLocal()
    try:
        page = db.query(Page).filter(Page.id == page_id).first()
        if not page:
            logger.error(f"Page {page_id} not found in DB")
            return

        if not meili_client.is_available:
            logger.warning("Meilisearch is not available, skipping index write")
            return

        # Prepare document
        doc = {
            "id": str(page.id),
            "crawl_id": str(crawl_id),
            "url": page.url,
            "title": page.title or "",
            "full_text": (page.full_text or "")[:50000],  # Limit searchable text length
            "meta_description": page.meta_description or "",
            "ai_category": page.ai_category or "other",
            "ai_tags": page.ai_tags or [],
            "ai_keywords": page.ai_keywords or [],
            "content_type": "page",
            "crawled_at": page.crawled_at.isoformat() if page.crawled_at else None,
            "word_count": page.word_count or 0,
        }

        index_uid = f"crawl_{crawl_id.replace('-', '_')}"

        # Ensure index exists
        search_idx = (
            db.query(SearchIndex).filter(SearchIndex.crawl_id == crawl_id).first()
        )
        if not search_idx:
            meili_client.create_index(index_uid)
            search_idx = SearchIndex(
                crawl_id=crawl_id,
                user_id=page.user_id,
                meilisearch_index_uid=index_uid,
                index_status="building",
                last_indexed_at=datetime.now(timezone.utc),
            )
            db.add(search_idx)
            db.commit()

        # Index document
        meili_client.add_documents(index_uid, [doc])

        # Update stats
        search_idx.total_documents = (search_idx.total_documents or 0) + 1
        search_idx.last_indexed_at = datetime.now(timezone.utc)
        search_idx.index_status = "ready"
        db.commit()

    except Exception as e:
        logger.error(f"Indexing failed for page {page_id}: {e}")
        db.rollback()
    finally:
        db.close()


@celery.task(name="app.tasks.index_tasks.generate_report")
def generate_report(crawl_id: str):
    """Celery task to compile crawl metrics and create a final PDF/HTML summary report."""
    logger.info(f"Generating report for crawl {crawl_id}")
    db = SyncSessionLocal()
    try:
        crawl = db.query(Crawl).filter(Crawl.id == crawl_id).first()
        if not crawl:
            logger.error(f"Crawl {crawl_id} not found in DB")
            return

        # 1. Compile Stats
        pages = db.query(Page).filter(Page.crawl_id == crawl_id).all()
        total_pages = len(pages)
        crawled_pages = sum(1 for p in pages if p.crawl_status == "crawled")
        failed_pages = sum(1 for p in pages if p.crawl_status == "failed")
        word_counts = [p.word_count for p in pages if p.word_count]
        avg_word_count = sum(word_counts) / len(word_counts) if word_counts else 0

        stats = {
            "total_pages": total_pages,
            "crawled_pages": crawled_pages,
            "failed_pages": failed_pages,
            "avg_word_count": round(avg_word_count, 1),
            "images_extracted": crawl.images_extracted or 0,
            "pdfs_extracted": crawl.pdfs_extracted or 0,
            "emails_extracted": crawl.emails_extracted or 0,
            "phones_extracted": crawl.phones_extracted or 0,
            "tables_extracted": crawl.tables_extracted or 0,
            "duration_seconds": crawl.duration_seconds or 0,
        }

        # 2. Compile Categories
        categories_dict = {}
        for p in pages:
            cat = p.ai_category or "other"
            categories_dict[cat] = categories_dict.get(cat, 0) + 1

        # 3. Top Keywords
        top_kws = (
            db.query(Keyword).filter(Keyword.crawl_id == crawl_id).order_freq_desc
        ) = (
            db.query(Keyword)
            .filter(Keyword.crawl_id == crawl_id)
            .order_by(Keyword.frequency.desc())
            .limit(20)
            .all()
        )

        keywords_list = [
            {"keyword": kw.keyword, "frequency": kw.frequency, "score": kw.score}
            for kw in top_kws
        ]

        # 4. Contacts Summary
        contacts = db.query(Contact).filter(Contact.crawl_id == crawl_id).all()
        emails_list = [c.value for c in contacts if c.contact_type == "email"]
        phones_list = [c.value for c in contacts if c.contact_type == "phone"]
        socials_list = [c.value for c in contacts if c.contact_type == "social"]

        contact_summary = {
            "emails": emails_list[:50],
            "phones": phones_list[:50],
            "socials": socials_list[:50],
            "total_emails": len(emails_list),
            "total_phones": len(phones_list),
            "total_socials": len(socials_list),
        }

        # 5. Error Summary
        errors = [p.error_message for p in pages if p.error_message]
        error_counts = {}
        for err in errors:
            short_err = err[:100] if err else "Unknown Error"
            error_counts[short_err] = error_counts.get(short_err, 0) + 1

        error_summary = {
            "total_errors": len(errors),
            "breakdown": [{"error": k, "count": v} for k, v in error_counts.items()],
        }

        # 6. AI Insights (Brief overview/description)
        ai_insights = (
            f"Crawl report for {crawl.url} completed on {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC. "
            f"The crawl successfully mapped {crawled_pages} pages, with an average word count of {int(avg_word_count)} words. "
            f"Discovered {len(emails_list)} email contacts and {len(phones_list)} phone numbers."
        )

        # Create Report
        report = Report(
            crawl_id=crawl_id,
            user_id=crawl.user_id,
            title=f"Crawl Report for {crawl.url.split('//')[-1].split('/')[0]}",
            summary=f"Analysis of {crawl.url} containing {total_pages} pages.",
            stats=stats,
            categories=categories_dict,
            top_keywords=keywords_list,
            contact_summary=contact_summary,
            error_summary=error_summary,
            ai_insights=ai_insights,
            is_public=False,
        )

        db.add(report)
        db.commit()
        logger.info(f"Report for crawl {crawl_id} created successfully")

    except Exception as e:
        logger.error(f"Failed to generate report for crawl {crawl_id}: {e}")
        db.rollback()
    finally:
        db.close()
