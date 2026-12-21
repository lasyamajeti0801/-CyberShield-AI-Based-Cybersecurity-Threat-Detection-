"""Tests for custom date-range and invalid timestamp handling in reports."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_custom_date_range_and_invalid_timestamp_reports():
    analyst = User.objects.create_user(
        username="rep_op",
        email="rep@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    bad = client.post(
        "/api/v1/reports/generate/",
        {"report_type": "CUSTOM", "period_start": "not-a-timestamp"},
        format="json",
    )
    assert bad.status_code == 400

    ok = client.post(
        "/api/v1/reports/generate/",
        {
            "report_type": "CUSTOM",
            "title": "Q4 Audit Snapshot",
            "period_start": "2026-12-01T00:00:00Z",
            "period_end": "2026-12-19T00:00:00Z",
        },
        format="json",
    )
    assert ok.status_code == 201
    assert ok.json()["report_type"] == "CUSTOM"
