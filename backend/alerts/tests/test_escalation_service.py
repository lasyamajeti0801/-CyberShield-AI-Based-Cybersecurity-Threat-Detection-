"""Tests for automated alert escalation from high-confidence detections."""
import pytest
from alerts.models import AlertSeverity, SecurityAlert
from alerts.services import escalate_threat_to_alert


@pytest.mark.django_db
def test_escalate_threat_to_alert_thresholds():
    ignored = escalate_threat_to_alert(
        source_ip="10.0.0.5", threat_category="NORMAL", confidence=0.95
    )
    assert ignored is None

    low_conf = escalate_threat_to_alert(
        source_ip="10.0.0.5", threat_category="DOS_INDICATOR", confidence=0.60
    )
    assert low_conf is None

    alert = escalate_threat_to_alert(
        source_ip="10.0.0.99",
        threat_category="DOS_INDICATOR",
        confidence=0.95,
        target_asset="fw-edge-01",
    )
    assert alert is not None
    assert alert.severity == AlertSeverity.CRITICAL
    assert SecurityAlert.objects.count() == 1
