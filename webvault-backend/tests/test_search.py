"""Tests for search endpoints and search history."""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.page import Page
from app.models.crawl import Crawl


@pytest.fixture
async def auth_header(client: AsyncClient) -> dict:
    """Helper fixture to register a user, login, and get the auth headers."""
    payload = {
        "email": "searchuser@example.com",
        "username": "searchuser",
        "password": "Password123!"
    }
    await client.post("/api/v1/auth/register", json=payload)

    login_payload = {
        "email": "searchuser@example.com",
        "password": "Password123!"
    }
    login_response = await client.post("/api/v1/auth/login", json=login_payload)
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_search_endpoint_fallback(client: AsyncClient, auth_header: dict, db: AsyncSession):
    """Test search endpoint falling back to SQL search."""
    # Get current user ID
    import uuid
    response_me = await client.get("/api/v1/auth/me", headers=auth_header)
    user_id = uuid.UUID(response_me.json()["id"])

    # Create dummy crawl
    crawl = Crawl(
        user_id=user_id,
        url="https://testsearch.com",
        status="completed"
    )
    db.add(crawl)
    await db.commit()
    await db.refresh(crawl)

    # Create page to search
    page = Page(
        crawl_id=crawl.id,
        user_id=user_id,
        url="https://testsearch.com/about",
        title="About Us Page",
        full_text="This is a test webpage about WebVault application search functionality.",
        ai_category="about",
        ai_tags=["about", "info"],
        ai_keywords=["webvault", "search"]
    )
    db.add(page)
    await db.commit()

    # Search query
    search_payload = {
        "query": "WebVault",
        "crawl_id": str(crawl.id),
        "filters": {"ai_category": ["about"]},
        "page_number": 1,
        "page_size": 10
    }

    response = await client.post("/api/v1/search", json=search_payload, headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "WebVault"
    assert data["total_hits"] >= 1
    assert len(data["results"]) >= 1
    assert data["results"][0]["title"] == "About Us Page"


@pytest.mark.asyncio
async def test_search_history(client: AsyncClient, auth_header: dict, db: AsyncSession):
    """Test tracking search history and clearing it."""
    # Run a search to generate history
    search_payload = {
        "query": "learning",
        "page_number": 1,
        "page_size": 10
    }
    await client.post("/api/v1/search", json=search_payload, headers=auth_header)

    # Get history
    history_response = await client.get("/api/v1/search/history", headers=auth_header)
    assert history_response.status_code == 200
    history_data = history_response.json()
    assert len(history_data) >= 1
    assert history_data[0]["query"] == "learning"

    # Clear history
    clear_response = await client.delete("/api/v1/search/history", headers=auth_header)
    assert clear_response.status_code == 204

    # Get history again
    history_response2 = await client.get("/api/v1/search/history", headers=auth_header)
    assert len(history_response2.json()) == 0
