"""Security hardening, RBAC enforcement, and invalid-input validation tests."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_unauthenticated_access_blocked_on_protected_endpoints():
    client = APIClient()
    for path in (
        "/api/v1/analytics/dashboard/",
        "/api/v1/monitoring/logs/",
        "/api/v1/alerts/",
        "/api/v1/incidents/",
        "/api/v1/audit/logs/",
        "/api/v1/reports/",
    ):
        assert client.get(path).status_code == 401


@pytest.mark.django_db
def test_viewer_cannot_mutate_security_resources():
    viewer = User.objects.create_user(
        username="ro_viewer",
        email="ro@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.VIEWER,
    )
    client = APIClient()
    client.force_authenticate(user=viewer)

    # Read access allowed
    assert client.get("/api/v1/analytics/dashboard/").status_code == 200
    assert client.get("/api/v1/alerts/").status_code == 200

    # Write access denied across SOC endpoints
    assert client.post("/api/v1/alerts/", {"title": "Test", "severity": "LOW"}, format="json").status_code == 403
    assert client.post("/api/v1/incidents/", {"title": "Test", "description": "x"}, format="json").status_code == 403
    assert client.post("/api/v1/assets/", {"device_name": "x"}, format="json").status_code == 403
    assert client.post("/api/v1/threats/phishing/analyze/", {"url": "http://example.invalid"}, format="json").status_code == 403


@pytest.mark.django_db
def test_invalid_file_upload_and_malformed_inputs_rejected():
    analyst = User.objects.create_user(
        username="sec_val",
        email="val@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    bad_file = SimpleUploadedFile("payload.exe", b"MZ-fake-binary", content_type="application/octet-stream")
    res = client.post("/api/v1/monitoring/ingest/", {"file": bad_file}, format="multipart")
    assert res.status_code == 400

    bad_ds = SimpleUploadedFile("notes.txt", b"hello", content_type="text/plain")
    res_ds = client.post("/api/v1/monitoring/datasets/", {"file": bad_ds}, format="multipart")
    assert res_ds.status_code == 400

    bad_phish = client.post("/api/v1/threats/phishing/analyze/", {}, format="json")
    assert bad_phish.status_code == 400

    bad_anom = client.post(
        "/api/v1/anomalies/detect/",
        {"detector_type": "invalid_algo", "records": [{"src_bytes": 100}]},
        format="json",
    )
    assert bad_anom.status_code == 400
