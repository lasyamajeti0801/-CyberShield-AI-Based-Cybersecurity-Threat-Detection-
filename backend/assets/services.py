"""Asset risk calculation service aggregating open vulnerabilities and criticality."""
from vulnerabilities.models import RemediationStatus
from .models import Asset, RiskLevel

CRITICALITY_BASE = {
    RiskLevel.CRITICAL: 30.0,
    RiskLevel.HIGH: 20.0,
    RiskLevel.MEDIUM: 12.0,
    RiskLevel.LOW: 5.0,
}


def recalculate_asset_risk(asset: Asset) -> Asset:
    """Recompute asset risk score and security_risk_level from open CVEs + criticality."""
    base = CRITICALITY_BASE.get(asset.criticality, 10.0)
    open_vulns = asset.vulnerabilities.filter(
        remediation_status__in=[RemediationStatus.OPEN, RemediationStatus.IN_PROGRESS]
    )
    vuln_penalty = sum(float(v.cvss_score) * 3.5 for v in open_vulns)
    score = round(min(100.0, base + vuln_penalty), 2)

    if score >= 75.0:
        level = RiskLevel.CRITICAL
    elif score >= 50.0:
        level = RiskLevel.HIGH
    elif score >= 25.0:
        level = RiskLevel.MEDIUM
    else:
        level = RiskLevel.LOW

    asset.risk_score = score
    asset.security_risk_level = level
    asset.save(update_fields=["risk_score", "security_risk_level"])
    return asset
