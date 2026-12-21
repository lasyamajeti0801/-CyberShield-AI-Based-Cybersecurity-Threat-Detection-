"""Tests for ThreatIndicator filtering, search, and validation."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_threat_intel_filters_and_empty_import_rejected():
    analyst = User.objects.create_user(
        username="intel_eng",
        email="intel@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    assert client.post("/api/v1/intelligence/import_feed/", {"indicators": []}, format="json").status_code == 400

    client.post(
        "/api/v1/intelligence/import_feed/",
        {
            "indicators": [
                {"indicator_type": "IP", "value": "198.51.100.12", "severity": "HIGH"},
                {"indicator_type": "HASH", "value": "a" * 64, "severity": "CRITICAL"},
            ]
        },
        format="json",
    )
    res = client.get("/api/v1/intelligence/?indicator_type=HASH")
    assert res.status_code == 200
    assert res.json()["count"] == 1
