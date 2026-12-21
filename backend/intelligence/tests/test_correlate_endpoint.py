"""Tests for /api/v1/intelligence/correlate/ IOC matching endpoint."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from intelligence.models import IndicatorType, ThreatIndicator
from monitoring.models import NetworkTrafficLog


@pytest.mark.django_db
def test_intelligence_correlate_endpoint():
    analyst = User.objects.create_user(
        username="intel_cor",
        email="icor@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    ThreatIndicator.objects.create(
        indicator_type=IndicatorType.IP,
        value="198.51.100.222",
        category="C2_NODE",
        severity="CRITICAL",
        is_active=True,
    )
    NetworkTrafficLog.objects.create(
        source_ip="10.0.1.9",
        destination_ip="198.51.100.222",
        protocol="TCP",
    )

    client = APIClient()
    client.force_authenticate(user=analyst)
    res = client.get("/api/v1/intelligence/correlate/")
    assert res.status_code == 200
    assert res.json()["match_count"] == 1
    assert res.json()["matches"][0]["indicator_value"] == "198.51.100.222"
