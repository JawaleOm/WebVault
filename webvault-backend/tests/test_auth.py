"""Tests for authentication endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_user(client: AsyncClient):
    """Test user registration."""
    payload = {
        "email": "testuser@example.com",
        "username": "testuser",
        "full_name": "Test User",
        "password": "Password123!"
    }
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "testuser@example.com"
    assert data["username"] == "testuser"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_user_duplicate_email(client: AsyncClient):
    """Test duplicate user registration fails."""
    payload = {
        "email": "duplicate@example.com",
        "username": "user1",
        "password": "Password123!"
    }
    # First registration
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 201

    # Second registration with same email
    payload["username"] = "user2"
    response = await client.post("/api/v1/auth/register", json=payload)
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_login_user(client: AsyncClient):
    """Test user login."""
    # Register first
    payload = {
        "email": "loginuser@example.com",
        "username": "loginuser",
        "password": "Password123!"
    }
    await client.post("/api/v1/auth/register", json=payload)

    # Login
    login_payload = {
        "email": "loginuser@example.com",
        "password": "Password123!"
    }
    response = await client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(client: AsyncClient):
    """Test login with wrong credentials."""
    login_payload = {
        "email": "nonexistent@example.com",
        "password": "WrongPassword!"
    }
    response = await client.post("/api/v1/auth/login", json=login_payload)
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_me(client: AsyncClient):
    """Test fetching details of current logged-in user."""
    # Register and Login
    payload = {
        "email": "meuser@example.com",
        "username": "meuser",
        "password": "Password123!"
    }
    await client.post("/api/v1/auth/register", json=payload)

    login_payload = {
        "email": "meuser@example.com",
        "password": "Password123!"
    }
    login_response = await client.post("/api/v1/auth/login", json=login_payload)
    token = login_response.json()["access_token"]

    # Access /me
    headers = {"Authorization": f"Bearer {token}"}
    response = await client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "meuser@example.com"
    assert data["username"] == "meuser"
