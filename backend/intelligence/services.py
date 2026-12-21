"""Threat intelligence IOC correlation against network traffic logs."""
from typing import Dict, List
from monitoring.models import NetworkTrafficLog
from .models import IndicatorType, ThreatIndicator


def correlate_active_ip_indicators(limit: int = 500) -> List[Dict[str, object]]:
    """Match active IP threat indicators against recent NetworkTrafficLog source/destination IPs."""
    active_ips = {
        ind.value: ind
        for ind in ThreatIndicator.objects.filter(
            indicator_type=IndicatorType.IP, is_active=True
        )
    }
    if not active_ips:
        return []

    matches: List[Dict[str, object]] = []
    for log in NetworkTrafficLog.objects.all()[:limit]:
        matched = active_ips.get(log.source_ip) or active_ips.get(log.destination_ip)
        if matched:
            matches.append(
                {
                    "traffic_log_id": str(log.id),
                    "source_ip": log.source_ip,
                    "destination_ip": log.destination_ip,
                    "indicator_id": str(matched.id),
                    "indicator_value": matched.value,
                    "category": matched.category,
                    "severity": matched.severity,
                    "source_feed": matched.source_feed,
                }
            )
    return matches
