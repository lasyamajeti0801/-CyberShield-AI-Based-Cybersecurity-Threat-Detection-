"""Tests for network traffic ingestion, analytics, and dataset upload validation."""
import io
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_json_and_csv_traffic_ingestion_and_analytics():
    analyst = User.objects.create_user(
        username="net_analyst",
        email="net@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    res = client.post(
        "/api/v1/monitoring/ingest/",
        {
            "dataset_source": "UNIT_TEST",
            "records": [
                {
                    "source_ip": "10.0.0.15",
                    "destination_ip": "172.16.1.5",
                    "protocol": "TCP",
                    "src_bytes": 1500,
                    "dst_bytes": 4200,
                    "packet_count": 20,
                    "label": "NORMAL",
                },
                {
                    "source_ip": "10.0.0.88",
                    "destination_ip": "172.16.1.5",
                    "protocol": "TCP",
                    "src_bytes": 64000,
                    "dst_bytes": 100,
                    "packet_count": 1200,
                    "syn_flag_count": 400,
                    "label": "DOS",
                },
            ],
        },
        format="json",
    )
    assert res.status_code == 201
    assert res.json()["ingested"] == 2

    analytics = client.get("/api/v1/monitoring/analytics/")
    assert analytics.status_code == 200
    data = analytics.json()
    assert data["summary"]["total_events"] == 2
    assert data["summary"]["total_bandwidth_bytes"] == 69800

    # Test CSV upload
    csv_bytes = b"source_ip,destination_ip,protocol,src_bytes,dst_bytes,packet_count,label\n192.168.1.5,10.0.0.1,UDP,500,300,5,NORMAL\n"
    csv_file = SimpleUploadedFile("traffic.csv", csv_bytes, content_type="text/csv")
    csv_res = client.post("/api/v1/monitoring/ingest/", {"file": csv_file}, format="multipart")
    assert csv_res.status_code == 201
    assert csv_res.json()["ingested"] == 1


@pytest.mark.django_db
def test_dataset_upload_and_synthetic_generation():
    analyst = User.objects.create_user(
        username="ds_analyst",
        email="ds@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    res = client.post(
        "/api/v1/monitoring/datasets/",
        {"name": "Synth-Test", "dataset_type": "CUSTOM", "generate_synthetic": True, "rows": 120},
        format="json",
    )
    assert res.status_code == 201
    assert res.json()["is_valid"] is True
    assert res.json()["row_count"] == 120
