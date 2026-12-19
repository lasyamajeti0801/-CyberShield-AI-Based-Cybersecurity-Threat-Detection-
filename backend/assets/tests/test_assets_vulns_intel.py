"""Tests for asset inventory, vulnerability CVSS imports, and threat intel feeds."""
import pytest
from rest_framework.test import APIClient
from authentication.models import User, UserRole


@pytest.mark.django_db
def test_assets_vulnerabilities_and_threat_intel_crud_and_imports():
    analyst = User.objects.create_user(
        username="sec_eng",
        email="eng@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    client = APIClient()
    client.force_authenticate(user=analyst)

    asset_res = client.post(
        "/api/v1/assets/",
        {
            "device_name": "app-prod-01",
            "ip_address": "10.10.1.25",
            "asset_type": "SERVER",
            "operating_system": "Ubuntu 24.04",
            "owner": "Core Infra",
            "criticality": "HIGH",
            "security_risk_level": "MEDIUM",
            "risk_score": 45.0,
        },
        format="json",
    )
    assert asset_res.status_code == 201

    vuln_res = client.post(
        "/api/v1/vulnerabilities/import_report/",
        {
            "vulnerabilities": [
                {
                    "cve_id": "CVE-2026-1042",
                    "title": "OpenSSL TLS Buffer Overread",
                    "cvss_score": 9.4,
                    "asset_name": "app-prod-01",
                    "remediation_recommendation": "Upgrade OpenSSL package to 3.3.2+",
                }
            ]
        },
        format="json",
    )
    assert vuln_res.status_code == 201
    assert vuln_res.json()["results"][0]["severity"] == "CRITICAL"

    intel_res = client.post(
        "/api/v1/intelligence/import_feed/",
        {
            "indicators": [
                {
                    "indicator_type": "DOMAIN",
                    "value": "malicious-c2.example.invalid",
                    "category": "BOTNET_C2",
                    "severity": "CRITICAL",
                    "confidence": 0.96,
                    "source_feed": "CISA-Advisory",
                }
            ]
        },
        format="json",
    )
    assert intel_res.status_code == 201
    search_res = client.get("/api/v1/intelligence/?search=malicious-c2")
    assert search_res.status_code == 200
    assert search_res.json()["count"] == 1
