"""Tests for asset risk recalculation service."""
import pytest
from assets.models import Asset, RiskLevel
from assets.services import recalculate_asset_risk
from vulnerabilities.models import Vulnerability


@pytest.mark.django_db
def test_recalculate_asset_risk_escalates_with_open_cves():
    asset = Asset.objects.create(device_name="db-finance-01", criticality=RiskLevel.CRITICAL)
    Vulnerability.objects.create(
        cve_id="CVE-2026-9001",
        title="Critical DB Flaw",
        cvss_score=9.8,
        affected_asset=asset,
    )
    Vulnerability.objects.create(
        cve_id="CVE-2026-9002",
        title="High Auth Flaw",
        cvss_score=8.0,
        affected_asset=asset,
    )
    updated = recalculate_asset_risk(asset)
    assert updated.risk_score >= 75.0
    assert updated.security_risk_level == RiskLevel.CRITICAL
