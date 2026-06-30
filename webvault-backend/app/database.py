"""SQLAlchemy database engine and session management."""

import json
import socket
import sqlite3
from typing import AsyncGenerator
from urllib.parse import urlparse

from loguru import logger
from sqlalchemy import ARRAY, create_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

# ─── Register SQLite adapters for Python lists (ARRAY fallback) ───
sqlite3.register_adapter(list, lambda l: json.dumps(l))
sqlite3.register_converter("JSON", lambda b: json.loads(b.decode()))


# ─── Custom SQLite compilation for PostgreSQL Types ───
@compiles(JSONB, "sqlite")
def compile_jsonb_sqlite(element, compiler, **kw):
    """Compile JSONB as JSON in SQLite."""
    return "JSON"


@compiles(ARRAY, "sqlite")
def compile_array_sqlite(element, compiler, **kw):
    """Compile ARRAY as TEXT in SQLite."""
    return "TEXT"


import uuid as py_uuid

# ─── Monkeypatch PostgreSQL UUID type to support SQLite text representation ───
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

original_bind_processor = PG_UUID.bind_processor
original_result_processor = PG_UUID.result_processor


def patched_bind_processor(self, dialect):
    if dialect.name == "sqlite":
        if self.as_uuid:

            def process(value):
                if value is not None:
                    if isinstance(value, str):
                        try:
                            return py_uuid.UUID(value).hex
                        except ValueError:
                            return value.replace("-", "")
                    try:
                        return value.hex
                    except AttributeError:
                        return str(value).replace("-", "")
                return None

            return process
    return original_bind_processor(self, dialect)


def patched_result_processor(self, dialect, coltype):
    if dialect.name == "sqlite":
        if self.as_uuid:

            def process(value):
                if value is not None:
                    if isinstance(value, py_uuid.UUID):
                        return value
                    try:
                        return py_uuid.UUID(value)
                    except ValueError:
                        # Fallback for unexpected formats
                        return py_uuid.UUID(hex=str(value).replace("-", ""))
                return None

            return process
    return original_result_processor(self, dialect, coltype)


PG_UUID.bind_processor = patched_bind_processor
PG_UUID.result_processor = patched_result_processor


def is_database_reachable(url: str) -> bool:
    """Fast check to see if database host is reachable."""
    try:
        parsed = urlparse(url)
        netloc = parsed.netloc
        if "@" in netloc:
            netloc = netloc.split("@")[-1]
        if ":" in netloc:
            host, port = netloc.split(":")
            port = int(port)
        else:
            host = netloc
            port = 5432  # Default PostgreSQL port
        with socket.create_connection((host, port), timeout=1.0):
            return True
    except Exception:
        return False


is_sqlite = settings.database_url.startswith("sqlite")

# Fallback to SQLite if PostgreSQL is not reachable
if not is_sqlite and not is_database_reachable(settings.database_url):
    logger.warning(
        f"PostgreSQL database at {settings.database_url} is not reachable. "
        "Falling back to local SQLite database (webvault.db)."
    )
    settings.database_url = "sqlite+aiosqlite:///./webvault.db"
    settings.database_url_sync = "sqlite:///./webvault.db"
    is_sqlite = True

if is_sqlite:
    # Async engine for SQLite
    engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
        connect_args={"check_same_thread": False},
    )

    AsyncSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    # Sync engine for SQLite
    sync_engine = create_engine(
        settings.database_url_sync,
        echo=False,
        connect_args={"check_same_thread": False},
    )

    SyncSessionLocal = sessionmaker(
        bind=sync_engine,
        expire_on_commit=False,
    )
else:
    # Async engine for FastAPI
    engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
        pool_size=20,
        max_overflow=10,
        pool_pre_ping=True,
    )

    AsyncSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    # Sync engine for Celery workers
    sync_engine = create_engine(
        settings.database_url_sync,
        echo=False,
        pool_size=10,
        max_overflow=5,
        pool_pre_ping=True,
    )

    SyncSessionLocal = sessionmaker(
        bind=sync_engine,
        expire_on_commit=False,
    )


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""

    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency that provides an async database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def get_sync_db():
    """Provides a sync database session for Celery workers."""
    session = SyncSessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
