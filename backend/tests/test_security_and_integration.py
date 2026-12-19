"""Security hardening, RBAC enforcement, and invalid-input tests."""
import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_unauthenticated_access_rejected():
    client = APIClient()
    for path in (
        "/api/v1/analytics/dashboard/",
        "/api/v1/alerts/",
        "/api/v1/incidents/",
        "/api/v1/assets/",
        "/api/v1/audit/logs/",
        "/api/v1/threats/models/",
    ):
        assert client.get(path).status_code == 401


@pytest.mark.django_db
def test_readonly_viewer_cannot_mutate_resources():
    viewer = User.objects.create_user(
        username="ro_viewer",
        email="ro@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.VIEWER,
    )
    client = APIClient()
    client.force_authenticate(user=viewer)

    assert client.get("/api/v1/analytics/dashboard/").status_code == 200
    assert (
        client.post(
            "/api/v1/alerts/",
            {"title": "Unauthorized Alert", "severity": "HIGH"},
            format="json",
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/incidents/",
            {"title": "Unauthorized Incident", "description": "Blocked"},
            format="json",
        ).status_code
        == 403
    )
    assert (
        client.post(
            "/api/v1/assets/",
            {"device_name": "rogue-host"},
            format="json",
        ).status_code
        == 403
    )


@pytest.mark.django_db
def test_invalid_file_upload_and_sqli_search_safety():
    analyst = User.objects.create_user(
        username="sec_tester",
        email="tester@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    # Reject executable/script upload on traffic ingestion endpoint
    bad_file = SimpleUploadedFile("payload.exe", b"MZ...", content_type="application/octet-stream")
    res = client.post("/api/v1/monitoring/ingest/", {"file": bad_file}, format="multipart")
    assert res.status_code == 400

    # Parameterized ORM safely handles SQLi-like search strings
    sqli_res = client.get("/api/v1/assets/?search=' OR 1=1 --")
    assert sqli_res.status_code == 200
    assert sqli_res.json()["count"] == 0

    # Invalid phishing input rejected cleanly
    phish_bad = client.post("/api/v1/threats/phishing/analyze/", {}, format="json")
    assert phish_bad.status_code == 400
