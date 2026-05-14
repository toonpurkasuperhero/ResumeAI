"""
Tests for /health endpoint and user profile endpoints.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    response = await client.get("/health")
    assert response.status_code in (200, 503)
    data = response.json()
    assert "api" in data
    assert data["api"] == "ok"


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient, auth_headers: dict):
    response = await client.get("/api/v1/users/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["role"] == "free"
    assert "analyses_used_this_month" in data


@pytest.mark.asyncio
async def test_get_me_unauthorized(client: AsyncClient):
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_update_profile(client: AsyncClient, auth_headers: dict):
    response = await client.patch(
        "/api/v1/users/me",
        headers=auth_headers,
        json={"full_name": "Updated Name"},
    )
    assert response.status_code == 200
    assert response.json()["full_name"] == "Updated Name"


@pytest.mark.asyncio
async def test_get_referral_info(client: AsyncClient, auth_headers: dict):
    response = await client.get("/api/v1/users/me/referral", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "referral_code" in data
    assert "referral_url" in data


@pytest.mark.asyncio
async def test_usage_summary(client: AsyncClient, auth_headers: dict):
    response = await client.get("/api/v1/billing/usage", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["plan"] == "free"
    assert "analyses_used" in data
    assert "analyses_remaining" in data
    assert data["analyses_limit"] == 3  # FREE_ANALYSES_PER_MONTH default
