"""Tests for core health and OpenAPI schema endpoints."""
import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_health_endpoint_returns_healthy():
    client = APIClient()
    response = client.get("/api/v1/health/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["database"] == "connected"
    assert data["service"] == "CyberShield API"


@pytest.mark.django_db
def test_openapi_schema_accessible():
    client = APIClient()
    response = client.get("/api/v1/schema/")
    assert response.status_code == 200
