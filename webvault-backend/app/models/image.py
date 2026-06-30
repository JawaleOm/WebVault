"""Image model – extracted images from crawled pages."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Image(Base):
    __tablename__ = "images"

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
    alt_text = Column(Text)
    title = Column(Text)
    width = Column(Integer)
    height = Column(Integer)
    file_size_bytes = Column(Integer)
    mime_type = Column(String(50))
    local_path = Column(Text)
    is_downloaded = Column(Boolean, default=False)
    ai_description = Column(Text)
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    crawl = relationship("Crawl", back_populates="images")
    page = relationship("Page", back_populates="images")
