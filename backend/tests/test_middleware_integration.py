"""Integration tests for SecurityHeadersMiddleware on live API responses."""
import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_live_api_includes_security_headers_and_request_id():
    client = APIClient()
    resp = client.get("/api/v1/health/")
    assert resp.status_code == 200
    assert resp["X-Content-Type-Options"] == "nosniff"
    assert resp["X-Frame-Options"] == "DENY"
    assert "X-Request-ID" in resp
    assert "Permissions-Policy" in resp
