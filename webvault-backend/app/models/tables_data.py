"""Table data model – extracted HTML tables."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import ARRAY, Column, DateTime, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base


class TableData(Base):
    __tablename__ = "tables_data"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    crawl_id = Column(
        UUID(as_uuid=True),
        ForeignKey("crawls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    page_id = Column(
        UUID(as_uuid=True), ForeignKey("pages.id", ondelete="CASCADE"), nullable=True
    )
    user_id = Column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    table_html = Column(Text)
    table_data = Column(JSONB)
    headers = Column(ARRAY(Text))
    row_count = Column(Integer, default=0)
    col_count = Column(Integer, default=0)
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    crawl = relationship("Crawl", back_populates="tables")
    page = relationship("Page", back_populates="tables")
