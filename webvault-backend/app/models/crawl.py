"""Crawl model – represents a single crawl job."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    ARRAY,
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Crawl(Base):
    __tablename__ = "crawls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    project_id = Column(
        UUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="SET NULL"),
        nullable=True,
    )
    url = Column(Text, nullable=False, index=True)
    status = Column(String(50), default="pending", index=True)
    crawl_depth = Column(Integer, default=3)
    max_pages = Column(Integer, default=500)
    respect_robots = Column(Boolean, default=True)
    follow_external_links = Column(Boolean, default=False)
    include_pdfs = Column(Boolean, default=True)
    include_images = Column(Boolean, default=True)
    user_agent = Column(Text, default="WebVaultBot/1.0")

    # Counters
    pages_discovered = Column(Integer, default=0)
    pages_crawled = Column(Integer, default=0)
    pages_failed = Column(Integer, default=0)
    images_extracted = Column(Integer, default=0)
    pdfs_extracted = Column(Integer, default=0)
    emails_extracted = Column(Integer, default=0)
    phones_extracted = Column(Integer, default=0)
    tables_extracted = Column(Integer, default=0)
    keywords_extracted = Column(Integer, default=0)
    crawl_speed_pages_per_min = Column(Float, default=0)
    queue_size = Column(Integer, default=0)
    error_count = Column(Integer, default=0)

    # Timing
    started_at = Column(DateTime(timezone=True))
    completed_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Integer)

    # Extra data
    robots_txt_content = Column(Text)
    crawl_log = Column(ARRAY(Text), default=list)
    error_log = Column(JSONB, default=list)
    celery_task_id = Column(String(255))

    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    user = relationship("User", back_populates="crawls")
    project = relationship("Project", back_populates="crawls")
    pages = relationship("Page", back_populates="crawl", cascade="all, delete-orphan")
    images = relationship("Image", back_populates="crawl", cascade="all, delete-orphan")
    pdf_files = relationship(
        "PdfFile", back_populates="crawl", cascade="all, delete-orphan"
    )
    keywords = relationship(
        "Keyword", back_populates="crawl", cascade="all, delete-orphan"
    )
    contacts = relationship(
        "Contact", back_populates="crawl", cascade="all, delete-orphan"
    )
    links = relationship("Link", back_populates="crawl", cascade="all, delete-orphan")
    tables = relationship(
        "TableData", back_populates="crawl", cascade="all, delete-orphan"
    )
    reports = relationship(
        "Report", back_populates="crawl", cascade="all, delete-orphan"
    )
    search_indexes = relationship(
        "SearchIndex", back_populates="crawl", cascade="all, delete-orphan"
    )
