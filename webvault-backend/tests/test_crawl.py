"""Tests for crawl endpoints."""

from unittest.mock import MagicMock, patch
import pytest
from httpx import AsyncClient


@pytest.fixture(autouse=True)
def disable_celery_eager():
    """Disable Celery eager-mode for crawl tests to prevent executing tasks in background thread."""
    from celery_app import celery
    original = celery.conf.task_always_eager
    celery.conf.task_always_eager = False
    yield
    celery.conf.task_always_eager = original


@pytest.fixture
async def auth_header(client: AsyncClient) -> dict:
    """Helper fixture to register a user, login, and get the auth headers."""
    payload = {
        "email": "crawluser@example.com",
        "username": "crawluser",
        "password": "Password123!"
    }
    await client.post("/api/v1/auth/register", json=payload)

    login_payload = {
        "email": "crawluser@example.com",
        "password": "Password123!"
    }
    login_response = await client.post("/api/v1/auth/login", json=login_payload)
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_create_crawl_success(client: AsyncClient, auth_header: dict):
    """Test successfully initiating a crawl job."""
    crawl_payload = {
        "url": "https://example.com",
        "crawl_depth": 2,
        "max_pages": 10,
        "respect_robots": True,
        "follow_external_links": False,
        "include_pdfs": False,
        "include_images": False
    }

    mock_task = MagicMock()
    mock_task.id = "mocked-celery-task-id"

    with patch("app.services.crawl_service.start_crawl.delay", return_value=mock_task):
        response = await client.post("/api/v1/crawl", json=crawl_payload, headers=auth_header)
        assert response.status_code == 202
        data = response.json()
        assert data["status"] == "queued"
        assert data["celery_task_id"] == "mocked-celery-task-id"
        assert "crawl_id" in data


@pytest.mark.asyncio
async def test_list_crawls(client: AsyncClient, auth_header: dict):
    """Test listing crawl history for user."""
    # List empty
    response = await client.get("/api/v1/crawl", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert "crawls" in data
    assert "total" in data
    assert data["total"] == 0

    # Create a crawl to list
    crawl_payload = {
        "url": "https://example.com/blog",
        "crawl_depth": 1,
        "max_pages": 5,
        "respect_robots": True,
        "follow_external_links": False,
        "include_pdfs": False,
        "include_images": False
    }
    mock_task = MagicMock()
    mock_task.id = "mocked-task-list"
    with patch("app.services.crawl_service.start_crawl.delay", return_value=mock_task):
        await client.post("/api/v1/crawl", json=crawl_payload, headers=auth_header)

    # List again
    response = await client.get("/api/v1/crawl", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["crawls"][0]["url"] == "https://example.com/blog"


@pytest.mark.asyncio
async def test_get_crawl_detail(client: AsyncClient, auth_header: dict):
    """Test retrieving details for a specific crawl job."""
    # Create crawl
    crawl_payload = {
        "url": "https://example.com/about",
        "crawl_depth": 1,
        "max_pages": 5,
        "respect_robots": True,
        "follow_external_links": False,
        "include_pdfs": False,
        "include_images": False
    }
    mock_task = MagicMock()
    mock_task.id = "mocked-task-detail"
    with patch("app.services.crawl_service.start_crawl.delay", return_value=mock_task):
        res = await client.post("/api/v1/crawl", json=crawl_payload, headers=auth_header)
    crawl_id = res.json()["crawl_id"]

    # Get details
    response = await client.get(f"/api/v1/crawl/{crawl_id}", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == crawl_id
    assert data["url"] == "https://example.com/about"
