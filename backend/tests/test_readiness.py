"""Tests for /api/v1/health/ready/ readiness probe."""
import pytest
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_readiness_probe_reports_db_and_ml_dir():
    client = APIClient()
    resp = client.get("/api/v1/health/ready/")
    assert resp.status_code == 200
    data = resp.json()
    assert data["database"] == "connected"
    assert "ml_models_ready" in data
