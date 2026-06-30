"""Page model – represents a single crawled page."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    ARRAY,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Page(Base):
    __tablename__ = "pages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    crawl_id = Column(
        UUID(as_uuid=True),
        ForeignKey("crawls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    url = Column(Text, nullable=False, index=True)
    canonical_url = Column(Text)
    title = Column(Text)
    meta_description = Column(Text)
    meta_keywords = Column(ARRAY(Text))
    meta_author = Column(Text)
    meta_og_title = Column(Text)
    meta_og_description = Column(Text)
    meta_og_image = Column(Text)
    meta_twitter_card = Column(Text)

    # Headings
    h1_tags = Column(ARRAY(Text))
    h2_tags = Column(ARRAY(Text))
    h3_tags = Column(ARRAY(Text))

    # Content
    word_count = Column(Integer, default=0)
    paragraph_count = Column(Integer, default=0)
    full_text = Column(Text)

    # AI enrichment
    summary = Column(Text)
    ai_category = Column(String(255), index=True)
    ai_tags = Column(ARRAY(Text))
    ai_keywords = Column(ARRAY(Text))
    embedding_id = Column(String(255))
    language = Column(String(10))
    is_duplicate = Column(Boolean, default=False, index=True)
    duplicate_of = Column(UUID(as_uuid=True), ForeignKey("pages.id"), nullable=True)

    # HTTP info
    status_code = Column(Integer)
    content_type = Column(Text)
    load_time_ms = Column(Integer)
    page_size_bytes = Column(Integer)
    depth = Column(Integer, default=0)

    # Crawl status
    crawl_status = Column(String(50), default="pending")
    error_message = Column(Text)
    crawled_at = Column(DateTime(timezone=True))

    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    crawl = relationship("Crawl", back_populates="pages")
    images = relationship("Image", back_populates="page")
    pdf_files = relationship("PdfFile", back_populates="page")
    contacts = relationship("Contact", back_populates="page")
    links = relationship("Link", back_populates="source_page")
    tables = relationship("TableData", back_populates="page")
