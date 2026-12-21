"""Tests for threat intelligence IOC correlation engine."""
import pytest
from intelligence.models import IndicatorType, ThreatIndicator
from intelligence.services import correlate_active_ip_indicators
from monitoring.models import NetworkTrafficLog


@pytest.mark.django_db
def test_correlate_active_ip_indicators():
    ThreatIndicator.objects.create(
        indicator_type=IndicatorType.IP,
        value="203.0.113.77",
        category="BOTNET_C2",
        severity="CRITICAL",
        is_active=True,
    )
    NetworkTrafficLog.objects.create(
        source_ip="10.0.0.5",
        destination_ip="203.0.113.77",
        protocol="TCP",
    )
    NetworkTrafficLog.objects.create(
        source_ip="10.0.0.6",
        destination_ip="172.16.0.10",
        protocol="HTTPS",
    )
    matches = correlate_active_ip_indicators()
    assert len(matches) == 1
    assert matches[0]["indicator_value"] == "203.0.113.77"
    assert matches[0]["category"] == "BOTNET_C2"
