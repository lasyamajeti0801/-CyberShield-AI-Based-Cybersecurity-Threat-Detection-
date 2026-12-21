"""Tests for Isolation Forest and Autoencoder anomaly detection API endpoints."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_isolation_forest_and_autoencoder_api_endpoints(tmp_path, settings):
    settings.CYBERSHIELD_MODELS_DIR = tmp_path
    analyst = User.objects.create_user(
        username="anom_op",
        email="anom@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    sample = {
        "source_ip": "10.0.4.88",
        "duration": 0.2,
        "protocol": "TCP",
        "src_bytes": 75000,
        "dst_bytes": 80,
        "packet_count": 1100,
        "syn_flag_count": 430,
        "dst_port": 80,
    }
    for detector in ("isolation_forest", "autoencoder"):
        res = client.post(
            "/api/v1/anomalies/detect/",
            {"detector_type": detector, "threshold": 0.5, "records": [sample]},
            format="json",
        )
        assert res.status_code == 201
        assert res.json()["detector_type"] == detector

    hist = client.get("/api/v1/anomalies/history/")
    assert hist.status_code == 200
    assert hist.json()["total_analyzed"] == 2
