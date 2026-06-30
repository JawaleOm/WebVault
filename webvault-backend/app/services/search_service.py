"""Search service."""

import time
from datetime import datetime, timezone
from uuid import UUID

from loguru import logger
from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.page import Page
from app.models.search_history import SearchHistory
from app.schemas.search import SearchRequest, SearchResponse, SearchResultItem
from app.search.meilisearch_client import meili_client


class SearchService:
    """Service to handle full-text search and search history."""

    @staticmethod
    async def search(
        db: AsyncSession, user_id: UUID, request: SearchRequest
    ) -> SearchResponse:
        """Search across crawled pages using Meilisearch with a PostgreSQL fallback."""
        start_time = time.time()
        results = []
        total_hits = 0

        # Log to Search History
        sh = SearchHistory(
            user_id=user_id,
            crawl_id=request.crawl_id,
            query=request.query,
            filters=request.filters,
        )
        db.add(sh)
        await db.commit()

        # Try Meilisearch first if available
        if meili_client.is_available and request.crawl_id:
            index_uid = f"crawl_{str(request.crawl_id).replace('-', '_')}"
            try:
                ms_res = meili_client.search(
                    uid=index_uid,
                    query=request.query,
                    filters=request.filters,
                    page=request.page_number,
                    page_size=request.page_size,
                )
                total_hits = ms_res.get("estimatedTotalHits", 0)

                for hit in ms_res.get("hits", []):
                    # Extract highlight snippet
                    snippet = hit.get("_formatted", {}).get("full_text", "")
                    highlights = {"full_text": [snippet]} if snippet else {}

                    results.append(
                        SearchResultItem(
                            id=UUID(hit["id"]),
                            type="page",
                            url=hit["url"],
                            title=hit.get("title"),
                            snippet=snippet[:250],
                            highlights=highlights,
                            ai_category=hit.get("ai_category"),
                            ai_tags=hit.get("ai_tags", []),
                            score=0.9,
                            crawled_at=(
                                datetime.fromisoformat(hit["crawled_at"])
                                if hit.get("crawled_at")
                                else None
                            ),
                        )
                    )
            except Exception as e:
                logger.error(
                    f"Meilisearch query failed: {e}. Falling back to PostgreSQL search."
                )

        # Fallback to PostgreSQL
        if not results:
            # Query pages table using basic text search
            conditions = []
            if request.crawl_id:
                conditions.append(Page.crawl_id == request.crawl_id)
            conditions.append(Page.user_id == user_id)

            # Match query against title, full_text, meta_description
            search_query = f"%{request.query}%"
            conditions.append(
                or_(
                    Page.title.ilike(search_query),
                    Page.full_text.ilike(search_query),
                    Page.meta_description.ilike(search_query),
                )
            )

            # Apply category filters if present
            if request.filters and "ai_category" in request.filters:
                cats = request.filters["ai_category"]
                if isinstance(cats, list):
                    conditions.append(Page.ai_category.in_(cats))

            query_stmt = select(Page).where(and_(*conditions))
            count_stmt = select(func.count()).select_from(Page).where(and_(*conditions))

            total_hits_res = await db.execute(count_stmt)
            total_hits = total_hits_res.scalar() or 0

            offset = (request.page_number - 1) * request.page_size
            res = await db.execute(query_stmt.offset(offset).limit(request.page_size))
            pages = res.scalars().all()

            for page in pages:
                # Basic snippet extraction
                snippet = page.full_text[:250] if page.full_text else ""
                results.append(
                    SearchResultItem(
                        id=page.id,
                        type="page",
                        url=page.url,
                        title=page.title,
                        snippet=snippet,
                        highlights={},
                        ai_category=page.ai_category,
                        ai_tags=page.ai_tags or [],
                        score=0.5,
                        crawled_at=page.crawled_at,
                    )
                )

        # Update search history result count
        sh.result_count = total_hits
        await db.commit()

        processing_time = round((time.time() - start_time) * 1000, 2)
        return SearchResponse(
            query=request.query,
            total_hits=total_hits,
            processing_time_ms=processing_time,
            results=results,
        )

    @staticmethod
    async def get_history(db: AsyncSession, user_id: UUID, limit: int = 20):
        res = await db.execute(
            select(SearchHistory)
            .where(SearchHistory.user_id == user_id)
            .order_by(SearchHistory.created_at.desc())
            .limit(limit)
        )
        return list(res.scalars().all())

    @staticmethod
    async def clear_history(db: AsyncSession, user_id: UUID):
        history_res = await db.execute(
            select(SearchHistory).where(SearchHistory.user_id == user_id)
        )
        for sh in history_res.scalars().all():
            await db.delete(sh)
        await db.commit()
