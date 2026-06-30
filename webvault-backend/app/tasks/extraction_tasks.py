"""Extraction tasks – processes crawled page HTML to extract structured data."""

from loguru import logger

from app.database import SyncSessionLocal
from app.extractors.contact_extractor import ContactExtractor
from app.extractors.image_extractor import ImageExtractor
from app.extractors.link_extractor import LinkExtractor
from app.extractors.metadata_extractor import MetadataExtractor
from app.extractors.pdf_extractor import PdfExtractor
from app.extractors.table_extractor import TableExtractor
from app.extractors.text_extractor import TextExtractor
from app.models.contact import Contact
from app.models.crawl import Crawl
from app.models.image import Image as ImageModel
from app.models.link import Link
from app.models.page import Page
from app.models.pdf_file import PdfFile
from app.models.tables_data import TableData
from celery_app import celery


@celery.task(name="app.tasks.extraction_tasks.extract_page_data")
def extract_page_data(page_id: str, crawl_id: str, url: str, html: str):
    """Celery task to extract structured data from crawled HTML."""
    logger.info(f"Running extraction for page {page_id} ({url})")
    db = SyncSessionLocal()
    try:
        page = db.query(Page).filter(Page.id == page_id).first()
        if not page:
            logger.error(f"Page {page_id} not found in DB")
            return

        # 1. Text & Headings Extraction
        text_data = TextExtractor.extract(html)
        page.title = text_data["title"]
        page.h1_tags = text_data["h1_tags"]
        page.h2_tags = text_data["h2_tags"]
        page.h3_tags = text_data["h3_tags"]
        page.full_text = text_data["full_text"]
        page.word_count = text_data["word_count"]
        page.paragraph_count = text_data["paragraph_count"]

        # 2. Metadata Extraction
        meta_data = MetadataExtractor.extract(html)
        page.meta_description = meta_data["meta_description"]
        page.meta_keywords = meta_data["meta_keywords"]
        page.meta_author = meta_data["meta_author"]
        page.meta_og_title = meta_data["meta_og_title"]
        page.meta_og_description = meta_data["meta_og_description"]
        page.meta_og_image = meta_data["meta_og_image"]
        page.meta_twitter_card = meta_data["meta_twitter_card"]
        page.canonical_url = meta_data["canonical_url"]
        page.language = meta_data["language"]

        db.commit()

        # Update crawl stats counters
        crawl = db.query(Crawl).filter(Crawl.id == crawl_id).first()

        # 3. Images Extraction
        images = ImageExtractor.extract(html, url)
        for img in images:
            img_model = ImageModel(
                crawl_id=crawl_id,
                page_id=page_id,
                user_id=page.user_id,
                src_url=img["src_url"],
                alt_text=img["alt_text"],
                title=img["title"],
                width=img["width"],
                height=img["height"],
            )
            db.add(img_model)
        if crawl and images:
            crawl.images_extracted = (crawl.images_extracted or 0) + len(images)

        # 4. Tables Extraction
        tables = TableExtractor.extract(html)
        for tbl in tables:
            tbl_model = TableData(
                crawl_id=crawl_id,
                page_id=page_id,
                user_id=page.user_id,
                table_html=tbl["table_html"],
                table_data=tbl["table_data"],
                headers=tbl["headers"],
                row_count=tbl["row_count"],
                col_count=tbl["col_count"],
            )
            db.add(tbl_model)
        if crawl and tables:
            crawl.tables_extracted = (crawl.tables_extracted or 0) + len(tables)

        # 5. Contacts Extraction
        contacts = ContactExtractor.extract(html)
        added_contacts = 0
        for email in contacts["emails"]:
            # Check unique constraint in session/DB context to avoid duplicates in the same crawl
            existing = (
                db.query(Contact)
                .filter(
                    Contact.crawl_id == crawl_id,
                    Contact.contact_type == "email",
                    Contact.value == email["value"],
                )
                .first()
            )
            if not existing:
                c_model = Contact(
                    crawl_id=crawl_id,
                    page_id=page_id,
                    user_id=page.user_id,
                    contact_type="email",
                    value=email["value"],
                    context=email["context"],
                )
                db.add(c_model)
                added_contacts += 1

        for phone in contacts["phones"]:
            existing = (
                db.query(Contact)
                .filter(
                    Contact.crawl_id == crawl_id,
                    Contact.contact_type == "phone",
                    Contact.value == phone["value"],
                )
                .first()
            )
            if not existing:
                c_model = Contact(
                    crawl_id=crawl_id,
                    page_id=page_id,
                    user_id=page.user_id,
                    contact_type="phone",
                    value=phone["value"],
                    context=phone["context"],
                )
                db.add(c_model)
                added_contacts += 1

        for social in contacts["socials"]:
            existing = (
                db.query(Contact)
                .filter(
                    Contact.crawl_id == crawl_id,
                    Contact.contact_type == "social",
                    Contact.value == social["value"],
                )
                .first()
            )
            if not existing:
                c_model = Contact(
                    crawl_id=crawl_id,
                    page_id=page_id,
                    user_id=page.user_id,
                    contact_type="social",
                    value=social["value"],
                    context=social["context"],
                )
                db.add(c_model)
                added_contacts += 1

        if crawl:
            crawl.emails_extracted = (crawl.emails_extracted or 0) + len(
                contacts["emails"]
            )
            crawl.phones_extracted = (crawl.phones_extracted or 0) + len(
                contacts["phones"]
            )

        # 6. Links Extraction
        links = LinkExtractor.extract(html, url)
        for lnk in links:
            lnk_model = Link(
                crawl_id=crawl_id,
                source_page_id=page_id,
                user_id=page.user_id,
                href=lnk["href"],
                anchor_text=lnk["anchor_text"],
                is_internal=lnk["is_internal"],
                link_type=lnk["link_type"],
            )
            db.add(lnk_model)

        # 7. PDFs Discovery
        pdf_urls = PdfExtractor.discover_pdfs(html, url)
        for pdf_url in pdf_urls:
            # We will fetch and extract text from PDFs as a subtask or in place
            # Let's save a reference first
            pdf_model = PdfFile(
                crawl_id=crawl_id,
                page_id=page_id,
                user_id=page.user_id,
                src_url=pdf_url,
                file_name=pdf_url.split("/")[-1].split("?")[0],
            )
            db.add(pdf_model)
        if crawl and pdf_urls:
            crawl.pdfs_extracted = (crawl.pdfs_extracted or 0) + len(pdf_urls)

        db.commit()

        # Trigger AI Processing for this page
        from app.tasks.ai_tasks import ai_process_page

        ai_process_page.delay(page_id)

    except Exception as e:
        logger.error(f"Extraction failed for page {page_id}: {e}")
        db.rollback()
    finally:
        db.close()
