"""AI tasks – processes page text content with Ollama and KeyBERT."""

from loguru import logger

from app.ai.categorizer import Categorizer
from app.ai.keyword_extractor import KeywordExtractor
from app.ai.summarizer import Summarizer
from app.ai.tagger import Tagger
from app.database import SyncSessionLocal
from app.models.crawl import Crawl
from app.models.keyword import Keyword as KeywordModel
from app.models.page import Page
from celery_app import celery


@celery.task(name="app.tasks.ai_tasks.ai_process_page")
def ai_process_page(page_id: str):
    """Celery task to run local AI pipeline on page content."""
    logger.info(f"Running AI processing for page {page_id}")
    db = SyncSessionLocal()
    try:
        page = db.query(Page).filter(Page.id == page_id).first()
        if not page:
            logger.error(f"Page {page_id} not found in DB")
            return

        text = page.full_text or ""
        title = page.title or ""

        if not text or len(text.strip()) < 10:
            logger.warning(f"Page {page_id} has insufficient text for AI processing")
            # Trigger index anyway
            from app.tasks.index_tasks import index_page

            index_page.delay(page_id, str(page.crawl_id))
            return

        # 1. Summarization
        summary = Summarizer.summarize_sync(text, title)
        page.summary = summary

        # 2. Categorization
        category = Categorizer.categorize_sync(text, title)
        page.ai_category = category

        # 3. Tagging
        tags = Tagger.generate_tags_sync(text, title)
        page.ai_tags = tags

        # 4. Keyword Extraction
        keywords = KeywordExtractor.extract(text, top_n=10)
        ai_keywords = [kw["keyword"] for kw in keywords]
        page.ai_keywords = ai_keywords

        # Write keywords to keywords table
        for kw in keywords:
            # Check if keyword already exists for this crawl
            existing = (
                db.query(KeywordModel)
                .filter(
                    KeywordModel.crawl_id == page.crawl_id,
                    KeywordModel.keyword == kw["keyword"],
                )
                .first()
            )
            if existing:
                existing.frequency += 1
                if kw["score"] > (existing.score or 0.0):
                    existing.score = kw["score"]
            else:
                kw_model = KeywordModel(
                    crawl_id=page.crawl_id,
                    user_id=page.user_id,
                    keyword=kw["keyword"],
                    frequency=1,
                    score=kw["score"],
                    source=kw["source"],
                )
                db.add(kw_model)

        db.commit()

        # Update crawl keywords counter
        crawl = db.query(Crawl).filter(Crawl.id == page.crawl_id).first()
        if crawl:
            crawl.keywords_extracted = (crawl.keywords_extracted or 0) + len(keywords)
            db.commit()

        # 5. Trigger indexing task
        from app.tasks.index_tasks import index_page

        index_page.delay(page_id, str(page.crawl_id))

    except Exception as e:
        logger.error(f"AI processing failed for page {page_id}: {e}")
        db.rollback()
    finally:
        db.close()
