"""PDF file model."""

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


class PdfFile(Base):
    __tablename__ = "pdf_files"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    crawl_id = Column(
        UUID(as_uuid=True),
        ForeignKey("crawls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    page_id = Column(
        UUID(as_uuid=True),
        ForeignKey("pages.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    src_url = Column(Text, nullable=False)
    file_name = Column(Text)
    file_size_bytes = Column(Integer)
    page_count = Column(Integer)
    extracted_text = Column(Text)
    summary = Column(Text)
    ai_keywords = Column(ARRAY(Text))
    ai_category = Column(String(255))
    local_path = Column(Text)
    is_downloaded = Column(Boolean, default=False)
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    crawl = relationship("Crawl", back_populates="pdf_files")
    page = relationship("Page", back_populates="pdf_files")
