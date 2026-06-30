"""Meilisearch client wrapper."""

from typing import Any, Dict, List, Optional

from loguru import logger

try:
    import meilisearch

    HAS_MEILISEARCH = True
except ImportError:
    HAS_MEILISEARCH = False

from app.config import settings


class MeilisearchClient:
    """Client for Meilisearch full-text search engine."""

    def __init__(self):
        self._client = None
        self._available: Optional[bool] = None
        self._last_check_time = 0.0

    @property
    def client(self):
        if self._client is None and HAS_MEILISEARCH:
            try:
                self._client = meilisearch.Client(
                    settings.meilisearch_url,
                    settings.meili_master_key,
                    timeout=1.0,
                )
                self._client.health()
                self._available = True
            except Exception as e:
                logger.warning(f"Meilisearch not available: {e}")
                self._available = False
                self._client = None
        return self._client

    @property
    def is_available(self) -> bool:
        import time

        now = time.time()
        if self._available is None or not self._available:
            if self._last_check_time + 10.0 < now:
                self._last_check_time = now
                self._client = None  # Force reconnection check
                _ = self.client
        return self._available or False

    def create_index(self, uid: str, primary_key: str = "id"):
        """Create a Meilisearch index."""
        if not self.is_available:
            return None
        try:
            task = self.client.create_index(uid, {"primaryKey": primary_key})
            self.client.wait_for_task(task.task_uid)

            # Configure searchable and filterable attributes
            index = self.client.index(uid)
            index.update_searchable_attributes(
                [
                    "title",
                    "full_text",
                    "url",
                    "meta_description",
                    "ai_category",
                    "ai_tags",
                    "ai_keywords",
                ]
            )
            index.update_filterable_attributes(
                [
                    "ai_category",
                    "crawl_id",
                    "content_type",
                    "crawled_at",
                ]
            )
            index.update_sortable_attributes(["crawled_at", "word_count"])

            return index
        except Exception as e:
            logger.error(f"Failed to create Meilisearch index {uid}: {e}")
            return None

    def add_documents(self, uid: str, documents: List[Dict]):
        """Add documents to an index."""
        if not self.is_available:
            return
        try:
            index = self.client.index(uid)
            index.add_documents(documents)
        except Exception as e:
            logger.error(f"Failed to add documents to {uid}: {e}")

    def search(
        self,
        uid: str,
        query: str,
        filters: Dict = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict:
        """Search an index."""
        if not self.is_available:
            return {"hits": [], "estimatedTotalHits": 0, "processingTimeMs": 0}

        try:
            index = self.client.index(uid)
            params = {
                "offset": (page - 1) * page_size,
                "limit": page_size,
                "attributesToHighlight": ["title", "full_text"],
                "highlightPreTag": "<em>",
                "highlightPostTag": "</em>",
                "attributesToCrop": ["full_text"],
                "cropLength": 200,
            }

            if filters:
                filter_parts = []
                if "ai_category" in filters:
                    cats = filters["ai_category"]
                    if isinstance(cats, list):
                        cat_filters = " OR ".join(f'ai_category = "{c}"' for c in cats)
                        filter_parts.append(f"({cat_filters})")
                if "crawl_id" in filters:
                    filter_parts.append(f'crawl_id = "{filters["crawl_id"]}"')
                if filter_parts:
                    params["filter"] = " AND ".join(filter_parts)

            result = index.search(query, params)
            return result
        except Exception as e:
            logger.error(f"Meilisearch search failed: {e}")
            return {"hits": [], "estimatedTotalHits": 0, "processingTimeMs": 0}

    def delete_index(self, uid: str):
        """Delete an index."""
        if not self.is_available:
            return
        try:
            self.client.delete_index(uid)
        except Exception as e:
            logger.error(f"Failed to delete index {uid}: {e}")


meili_client = MeilisearchClient()
