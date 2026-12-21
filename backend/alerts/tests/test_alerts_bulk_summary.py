"""Tests for alerts /summary/ and /bulk_action/ endpoints."""
import pytest
from rest_framework.test import APIClient
from alerts.models import AlertSeverity, AlertStatus, SecurityAlert
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_alerts_summary_and_bulk_acknowledge_resolve():
    analyst = User.objects.create_user(
        username="bulk_op",
        email="bulk@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    a1 = SecurityAlert.objects.create(title="A1", severity=AlertSeverity.CRITICAL)
    a2 = SecurityAlert.objects.create(title="A2", severity=AlertSeverity.HIGH)

    client = APIClient()
    client.force_authenticate(user=analyst)

    summary = client.get("/api/v1/alerts/summary/")
    assert summary.status_code == 200
    assert summary.json()["total"] == 2

    bulk = client.post(
        "/api/v1/alerts/bulk_action/",
        {"ids": [str(a1.id), str(a2.id)], "action": "acknowledge"},
        format="json",
    )
    assert bulk.status_code == 200
    assert bulk.json()["updated"] == 2
    assert SecurityAlert.objects.filter(status=AlertStatus.ACKNOWLEDGED).count() == 2
