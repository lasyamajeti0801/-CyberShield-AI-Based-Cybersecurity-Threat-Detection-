"""Tests for /api/v1/assets/<id>/recalculate_risk/ endpoint."""
import pytest
from rest_framework.test import APIClient
from assets.models import Asset, RiskLevel
from authentication.models import User, UserRole
from vulnerabilities.models import Vulnerability


@pytest.mark.django_db
def test_asset_recalculate_risk_endpoint():
    analyst = User.objects.create_user(
        username="ast_recalc",
        email="astrec@cybershield.local",
        password="StrongPassword!2026",
        role=UserRole.SECURITY_ANALYST,
    )
    asset = Asset.objects.create(device_name="api-gw-01", criticality=RiskLevel.HIGH)
    Vulnerability.objects.create(
        cve_id="CVE-2026-4411", title="TLS Issue", cvss_score=9.2, affected_asset=asset
    )

    client = APIClient()
    client.force_authenticate(user=analyst)
    res = client.post(f"/api/v1/assets/{asset.id}/recalculate_risk/")
    assert res.status_code == 200
    assert res.json()["risk_score"] > 45.0
