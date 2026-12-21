"""Alert escalation helpers for high-confidence threat detections."""
from .consumers import broadcast_alert
from .models import AlertSeverity, SecurityAlert
from .serializers import SecurityAlertSerializer


def escalate_threat_to_alert(
    *,
    source_ip: str,
    threat_category: str,
    confidence: float,
    target_asset: str = "",
) -> SecurityAlert | None:
    """Automatically create and broadcast a SecurityAlert when threat confidence >= 0.80."""
    if confidence < 0.80 or threat_category == "NORMAL":
        return None
    severity = AlertSeverity.CRITICAL if confidence >= 0.92 else AlertSeverity.HIGH
    alert = SecurityAlert.objects.create(
        title=f"AI Escalation: {threat_category} from {source_ip}",
        description=f"Automated alert triggered by AI threat confidence {confidence:.2%}.",
        category=threat_category,
        severity=severity,
        source_ip=source_ip,
        target_asset=target_asset,
        confidence_score=confidence,
    )
    broadcast_alert(SecurityAlertSerializer(alert).data)
    return alert
