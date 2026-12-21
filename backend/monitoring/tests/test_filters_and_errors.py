"""Tests for network traffic filtering, ordering, and invalid upload error handling."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_traffic_protocol_filter_and_empty_ingest_rejected():
    analyst = User.objects.create_user(
        username="mon_f",
        email="monf@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    assert client.post("/api/v1/monitoring/ingest/", {"records": []}, format="json").status_code == 400

    client.post(
        "/api/v1/monitoring/ingest/",
        {
            "records": [
                {"source_ip": "10.0.1.1", "destination_ip": "10.0.2.1", "protocol": "UDP", "src_bytes": 200},
                {"source_ip": "10.0.1.2", "destination_ip": "10.0.2.2", "protocol": "SSH", "src_bytes": 400},
            ]
        },
        format="json",
    )
    udp_res = client.get("/api/v1/monitoring/logs/?protocol=UDP")
    assert udp_res.status_code == 200
    assert udp_res.json()["count"] == 1
