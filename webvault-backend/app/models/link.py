"""Link model – extracted hyperlinks."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Link(Base):
    __tablename__ = "links"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    crawl_id = Column(
        UUID(as_uuid=True),
        ForeignKey("crawls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_page_id = Column(
        UUID(as_uuid=True), ForeignKey("pages.id", ondelete="CASCADE"), nullable=True
    )
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    href = Column(Text, nullable=False)
    anchor_text = Column(Text)
    is_internal = Column(Boolean, default=True, index=True)
    is_broken = Column(Boolean, default=False)
    status_code = Column(Integer)
    link_type = Column(String(50))  # internal, external, mailto, tel, pdf, image, other
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    crawl = relationship("Crawl", back_populates="links")
    source_page = relationship("Page", back_populates="links")
