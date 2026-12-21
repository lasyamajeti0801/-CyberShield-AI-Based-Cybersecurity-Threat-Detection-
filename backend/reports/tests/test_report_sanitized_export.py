"""Tests for CSV formula-injection sanitization in SecurityReport exports."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_report_csv_export_sanitizes_formula_title():
    analyst = User.objects.create_user(
        username="rep_san",
        email="repsan@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    gen = client.post(
        "/api/v1/reports/generate/",
        {"report_type": "DAILY", "title": "=CMD|'/C calc'!A0"},
        format="json",
    )
    assert gen.status_code == 201
    rep_id = gen.json()["id"]

    csv_resp = client.get(f"/api/v1/reports/{rep_id}/export/?export_format=csv")
    assert csv_resp.status_code == 200
    assert b"'=CMD|" in csv_resp.content
