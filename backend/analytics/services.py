"""UBA detection and configurable Security Risk Scoring engine."""
from typing import Any, Dict, List
from django.db.models import Avg
from alerts.models import AlertStatus, SecurityAlert
from anomalies.models import AnomalyEvent
from assets.models import Asset
from audit.models import SystemConfiguration
from incidents.models import IncidentStatus, SecurityIncident
from threats.models import ThreatDetectionEvent
from vulnerabilities.models import RemediationStatus, Vulnerability
from .models import SecurityRiskSnapshot, UserBehaviorRecord


def evaluate_uba_record(record: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze an authentication telemetry record against user's historical baseline."""
    username = str(record.get("username", "unknown"))
    ip = str(record.get("source_ip", "10.0.0.1"))
    device = str(record.get("device_fingerprint", "Workstation-Browser"))
    login_hour = int(record.get("login_hour", 10))
    failed_attempts = int(record.get("failed_attempts", 0))

    prior = list(UserBehaviorRecord.objects.filter(username=username)[:20])
    known_ips = {p.source_ip for p in prior}
    known_devices = {p.device_fingerprint for p in prior}

    flags: List[str] = []
    score = 0.05

    if failed_attempts >= 4:
        score += min(0.45, 0.08 * failed_attempts)
        flags.append("FAILED_LOGIN_SPIKE")
    if login_hour < 6 or login_hour >= 22:
        score += 0.22
        flags.append("UNUSUAL_LOGIN_HOUR")
    if known_devices and device not in known_devices:
        score += 0.25
        flags.append("UNEXPECTED_DEVICE_CHANGE")
    if known_ips and ip not in known_ips:
        score += 0.20
        flags.append("ABNORMAL_IP_SHIFT")

    bounded = round(min(score, 0.99), 4)
    return {
        "uba_risk_score": bounded,
        "is_anomalous": bounded >= 0.50 or len(flags) >= 2,
        "anomaly_flags": flags if flags else ["NORMAL_BASELINE"],
    }


def calculate_security_risk_score(persist: bool = True) -> Dict[str, Any]:
    """Calculate configurable enterprise risk score in [0, 100] from live CyberShield telemetry."""
    cfg = SystemConfiguration.get_solo()

    total_threats = ThreatDetectionEvent.objects.filter(prediction="THREAT").count()
    critical_alerts = SecurityAlert.objects.filter(
        severity__in=["CRITICAL", "HIGH"], status__in=[AlertStatus.OPEN, AlertStatus.ACKNOWLEDGED]
    ).count()
    threat_component = min(100.0, total_threats * 4.5 + critical_alerts * 8.0)

    anom_avg = AnomalyEvent.objects.filter(is_anomaly=True).aggregate(avg=Avg("anomaly_score"))["avg"] or 0.0
    anom_count = AnomalyEvent.objects.filter(is_anomaly=True).count()
    anomaly_component = min(100.0, anom_avg * 60.0 + anom_count * 3.0)

    asset_avg = Asset.objects.aggregate(avg=Avg("risk_score"))["avg"] or 15.0
    asset_component = min(100.0, float(asset_avg))

    open_vulns = Vulnerability.objects.filter(
        remediation_status__in=[RemediationStatus.OPEN, RemediationStatus.IN_PROGRESS]
    )
    vuln_avg_cvss = open_vulns.aggregate(avg=Avg("cvss_score"))["avg"] or 0.0
    vuln_component = min(100.0, (vuln_avg_cvss * 7.5) + open_vulns.count() * 2.5)

    active_incidents = SecurityIncident.objects.exclude(
        status__in=[IncidentStatus.RESOLVED, IncidentStatus.CLOSED]
    ).count()
    incident_component = min(100.0, active_incidents * 14.0)

    w_t = cfg.risk_weight_threat
    w_a = cfg.risk_weight_anomaly
    w_as = cfg.risk_weight_asset
    w_v = cfg.risk_weight_vuln
    w_sum = max(w_t + w_a + w_as + w_v, 0.01)

    base_score = (
        threat_component * w_t
        + anomaly_component * w_a
        + asset_component * w_as
        + vuln_component * w_v
    ) / w_sum
    overall = round(min(100.0, base_score * 0.85 + incident_component * 0.15), 2)

    if overall >= 75:
        level = "CRITICAL"
    elif overall >= 50:
        level = "HIGH"
    elif overall >= 25:
        level = "MEDIUM"
    else:
        level = "LOW"

    weights = {
        "threat": w_t,
        "anomaly": w_a,
        "asset": w_as,
        "vulnerability": w_v,
    }
    if persist:
        SecurityRiskSnapshot.objects.create(
            overall_score=overall,
            risk_level=level,
            threat_component=round(threat_component, 2),
            anomaly_component=round(anomaly_component, 2),
            asset_component=round(asset_component, 2),
            vulnerability_component=round(vuln_component, 2),
            incident_component=round(incident_component, 2),
            weights_used=weights,
        )

    return {
        "overall_score": overall,
        "risk_level": level,
        "components": {
            "threat_component": round(threat_component, 2),
            "anomaly_component": round(anomaly_component, 2),
            "asset_component": round(asset_component, 2),
            "vulnerability_component": round(vuln_component, 2),
            "incident_component": round(incident_component, 2),
        },
        "weights": weights,
    }
