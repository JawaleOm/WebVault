"""Pytest configuration and fixtures for testing."""

import sqlite3
import json
from typing import AsyncGenerator
import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy import ARRAY

from app.database import Base, get_db as db_get_db
from app.dependencies import get_db as dep_get_db
from main import app


# ─── Register SQLite adapters for Python lists (ARRAY fallback) ───

sqlite3.register_adapter(list, lambda l: json.dumps(l))


# ─── Custom SQLite compilation for PostgreSQL Types ───

@compiles(JSONB, "sqlite")
def compile_jsonb_sqlite(element, compiler, **kw):
    """Compile JSONB as JSON in SQLite."""
    return "JSON"


@compiles(ARRAY, "sqlite")
def compile_array_sqlite(element, compiler, **kw):
    """Compile ARRAY as TEXT in SQLite."""
    return "TEXT"


# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture
async def setup_test_db():
    """Create database tables before running the test and drop them after."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture
async def db(setup_test_db) -> AsyncGenerator[AsyncSession, None]:
    """Provide a clean database session for each test case, rolling back any modifications."""
    async with TestingSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@pytest.fixture
async def client(db: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Provide an async test client for API requests and override both get_db dependencies."""
    async def _get_test_db():
        yield db

    app.dependency_overrides[db_get_db] = _get_test_db
    app.dependency_overrides[dep_get_db] = _get_test_db
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
        
    app.dependency_overrides.pop(db_get_db, None)
    app.dependency_overrides.pop(dep_get_db, None)
