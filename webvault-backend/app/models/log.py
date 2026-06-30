"""Log model."""

from datetime import datetime, timezone

from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID

from app.database import Base


class Log(Base):
    __tablename__ = "logs"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    crawl_id = Column(
        UUID(as_uuid=True),
        ForeignKey("crawls.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    level = Column(String(20), index=True)
    message = Column(Text, nullable=False)
    module = Column(String(100))
    extra = Column(JSONB, default=dict)
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), index=True
    )
