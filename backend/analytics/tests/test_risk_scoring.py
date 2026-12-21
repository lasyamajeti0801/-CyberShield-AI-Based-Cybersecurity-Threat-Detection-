"""Tests for configurable risk score calculation and snapshot persistence."""
import pytest
from rest_framework.test import APIClient
from alerts.models import AlertSeverity, SecurityAlert
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_risk_score_increases_with_critical_alerts_and_persists_history():
    analyst = User.objects.create_user(
        username="risk_op",
        email="risk@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    base = client.post("/api/v1/analytics/risk-score/").json()["overall_score"]
    for i in range(3):
        SecurityAlert.objects.create(
            title=f"Critical Alert {i}",
            severity=AlertSeverity.CRITICAL,
        )
    elevated = client.post("/api/v1/analytics/risk-score/").json()["overall_score"]
    assert elevated > base

    hist = client.get("/api/v1/analytics/risk-score/").json()["history"]
    assert len(hist) == 2
