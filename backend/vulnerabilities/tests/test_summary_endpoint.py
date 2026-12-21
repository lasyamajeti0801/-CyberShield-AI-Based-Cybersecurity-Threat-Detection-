"""Tests for /api/v1/vulnerabilities/summary/ endpoint."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole
from vulnerabilities.models import RemediationStatus, Vulnerability


@pytest.mark.django_db
def test_vulnerability_summary_endpoint():
    analyst = User.objects.create_user(
        username="vuln_sum",
        email="vsum@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    Vulnerability.objects.create(cve_id="CVE-2026-1111", title="Crit", cvss_score=9.4)
    Vulnerability.objects.create(
        cve_id="CVE-2026-1112",
        title="Fixed",
        cvss_score=7.2,
        remediation_status=RemediationStatus.REMEDIATED,
    )

    client = APIClient()
    client.force_authenticate(user=analyst)
    res = client.get("/api/v1/vulnerabilities/summary/")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 2
    assert data["open_count"] == 1
    assert data["average_cvss"] > 7.0
