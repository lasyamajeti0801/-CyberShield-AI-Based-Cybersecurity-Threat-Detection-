"""Tests for asset inventory filtering and duplicate device_name rejection."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_asset_filtering_and_duplicate_hostname_rejected():
    analyst = User.objects.create_user(
        username="ast_op",
        email="ast@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    payload = {
        "device_name": "fw-hq-01",
        "ip_address": "10.0.0.2",
        "asset_type": "NETWORK_DEVICE",
        "security_risk_level": "HIGH",
    }
    assert client.post("/api/v1/assets/", payload, format="json").status_code == 201
    assert client.post("/api/v1/assets/", payload, format="json").status_code == 400

    res = client.get("/api/v1/assets/?asset_type=NETWORK_DEVICE")
    assert res.status_code == 200
    assert res.json()["count"] == 1
