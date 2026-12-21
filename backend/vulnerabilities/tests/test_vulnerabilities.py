"""Tests for vulnerability CVSS auto-severity mapping and remediation status workflow."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_vulnerability_cvss_severity_levels_and_remediation():
    analyst = User.objects.create_user(
        username="vuln_eng",
        email="vuln@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    res = client.post(
        "/api/v1/vulnerabilities/import_report/",
        {
            "vulnerabilities": [
                {"cve_id": "CVE-2026-0001", "title": "Crit", "cvss_score": 9.5},
                {"cve_id": "CVE-2026-0002", "title": "High", "cvss_score": 7.5},
                {"cve_id": "CVE-2026-0003", "title": "Med", "cvss_score": 5.0},
                {"cve_id": "CVE-2026-0004", "title": "Low", "cvss_score": 2.1},
            ]
        },
        format="json",
    )
    assert res.status_code == 201
    severities = [v["severity"] for v in res.json()["results"]]
    assert severities == ["CRITICAL", "HIGH", "MEDIUM", "LOW"]

    first_id = res.json()["results"][0]["id"]
    upd = client.patch(
        f"/api/v1/vulnerabilities/{first_id}/",
        {"remediation_status": "REMEDIATED"},
        format="json",
    )
    assert upd.status_code == 200
    assert upd.json()["remediation_status"] == "REMEDIATED"
